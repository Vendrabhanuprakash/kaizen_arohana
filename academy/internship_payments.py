"""Admission checkout: issue an enrollment only after verified settlement."""
from decimal import Decimal
import hashlib
import hmac
import requests

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import StudentProfile
from .models import CertificatePayment, InternshipEnrollment, InternshipPayment, InternshipTrack, RedeemCode
from .payments import ID_PATTERN, api_request

def available(is_test):
    prefix = "rzp_test_" if is_test else "rzp_live_"
    return bool(settings.RAZORPAY_KEY_ID.startswith(prefix) and settings.RAZORPAY_KEY_SECRET
                and settings.RAZORPAY_WEBHOOK_SECRET and (is_test or settings.KAIZEN_PAID_INTERNSHIPS))

def track_for(user, slug):
    tracks = InternshipTrack.objects.filter(is_active=True)
    if not user.is_staff:
        tracks = tracks.filter(is_test=False)
    return get_object_or_404(tracks, slug=slug)

def price_and_coupon(track, code, lock=False, current=None):
    total = track.enrollment_price_inr * 100
    if not total:
        raise ValueError("The admission price is not configured.")
    if not code.strip():
        return total, None
    codes = RedeemCode.objects.select_for_update() if lock else RedeemCode.objects
    coupon = codes.filter(code=code.strip().upper(), active=True, test_only=track.is_test).first()
    if not coupon or (coupon.expires_at and coupon.expires_at <= timezone.now()):
        raise ValueError("Invalid or expired redeem code.")
    uses = coupon.internship_checkouts.exclude(status="SUPERSEDED")
    if current:
        uses = uses.exclude(pk=current.pk)
    if coupon.usage_limit is not None and coupon.checkouts.count() + uses.count() >= coupon.usage_limit:
        raise ValueError("This redeem code has reached its usage limit.")
    if not coupon.discount_value or (coupon.discount_type == "PERCENT" and coupon.discount_value > 100):
        raise ValueError("This redeem code is not configured correctly.")
    discount = total * coupon.discount_value // 100 if coupon.discount_type == "PERCENT" else coupon.discount_value * 100
    return max(0, total-discount), coupon

def fulfill(payment):
    """Call only within the settlement transaction; never charge certificates again."""
    if payment.status not in ("PAID", "REDEEMED"):
        return False
    enrollment, _ = InternshipEnrollment.objects.get_or_create(student=payment.student, track=payment.track,
        defaults={"certificate_price_inr": 0})
    if payment.enrollment_id != enrollment.pk:
        payment.enrollment = enrollment
        payment.save(update_fields=["enrollment"])
    return True

def apply_capture(payment, entity):
    if (not payment.order_id or entity.get("order_id") != payment.order_id or
            entity.get("amount") != payment.amount_paise or entity.get("currency") != "INR" or
            entity.get("status") != "captured" or entity.get("amount_refunded", 0) > 0):
        return False
    pid = entity.get("id", "")
    if not ID_PATTERN.fullmatch(pid):
        return False
    if payment.status == "DUPLICATE":
        return payment.payment_id == pid
    if payment.status == "PAID":
        return payment.payment_id == pid and fulfill(payment)
    if payment.status not in ("PENDING", "SUPERSEDED") or InternshipPayment.objects.exclude(pk=payment.pk).filter(payment_id=pid).exists() or CertificatePayment.objects.filter(payment_id=pid).exists():
        return False
    payment.payment_id = pid
    # A captured old order may arrive after the customer changed the code.
    # Retain it, but never grant a second enrollment or overwrite its payment.
    already_enrolled = InternshipEnrollment.objects.filter(student=payment.student, track=payment.track).exists()
    payment.status = "DUPLICATE" if already_enrolled else "PAID"
    payment.paid_at = timezone.now()
    payment.save(update_fields=["payment_id", "status", "paid_at"])
    if already_enrolled:
        return True
    InternshipPayment.objects.filter(student=payment.student, track=payment.track, status="PENDING").exclude(pk=payment.pk).update(status="SUPERSEDED")
    return fulfill(payment)


def active_payment(user, track, lock=False):
    rows = InternshipPayment.objects.select_for_update() if lock else InternshipPayment.objects
    return rows.filter(student=user, track=track).exclude(status__in=["SUPERSEDED", "DUPLICATE"]).order_by("-pk").first()


def check_replaceable(payment):
    if not payment.order_id:
        return
    if not available(payment.is_test):
        raise ValueError("Cannot check the previous order right now. Contact support before changing the code.")
    order = api_request("GET", "/orders/" + payment.order_id)
    # Do not replace orders that have any payment attempt or money received.
    # The old order remains in the database even if replaced.
    if (order.get("id") != payment.order_id or order.get("status") != "created"
            or order.get("attempts") != 0 or order.get("amount_paid") != 0):
        raise ValueError("Your previous order has a payment attempt. Please check its status or contact support before changing the redeem code.")


@login_required
def checkout(request, slug):
    track = track_for(request.user, slug)
    if InternshipEnrollment.objects.filter(student=request.user, track=track).exists():
        return redirect("academy:internship_workspace", slug=slug)
    profile, _ = StudentProfile.objects.get_or_create(user=request.user, defaults={"full_name": request.user.get_full_name() or request.user.username})
    if not profile.is_internship_ready():
        messages.warning(request, "Complete your academic profile before checking out.")
        return redirect(reverse("accounts:profile") + "?next=" + reverse("academy:internship_checkout", args=[slug]))

    current = active_payment(request.user, track)
    enabled = available(track.is_test)
    code = request.POST.get("code", current.coupon.code if current and current.coupon_id else "")[:40]
    error = ""
    preview_total = None
    action = request.POST.get("action", "")
    if request.method == "POST" and not current and action == "preview":
        try:
            preview_total, _ = price_and_coupon(track, code)
        except ValueError as exc:
            error = str(exc)

    if request.method == "POST" and action in ("change", "create"):
        try:
            with transaction.atomic():
                get_user_model().objects.select_for_update().get(pk=request.user.pk)
                current = active_payment(request.user, track, lock=True)
                if InternshipEnrollment.objects.filter(student=request.user, track=track).exists():
                    return redirect("academy:internship_workspace", slug=slug)
                if current and current.status != "PENDING":
                    raise ValueError("Please contact support about your previous payment.")

                if action == "change":
                    if not current:
                        raise ValueError("Refresh checkout and try again.")
                    amount, coupon = price_and_coupon(track, code, lock=True, current=current)
                    if amount and amount < 100:
                        raise ValueError("The remaining amount must be at least ₹1 or fully discounted.")
                    if amount != current.amount_paise or (coupon.pk if coupon else None) != current.coupon_id:
                        check_replaceable(current)
                        if current.order_id:
                            current.status = "SUPERSEDED"
                            current.save(update_fields=["status"])
                            current = InternshipPayment.objects.create(
                                student=request.user, track=track, coupon=coupon,
                                list_price_paise=track.enrollment_price_inr*100, amount_paise=amount,
                                is_test=track.is_test, status="PENDING")
                        else:
                            current.coupon = coupon
                            current.list_price_paise = track.enrollment_price_inr*100
                            current.amount_paise = amount
                            current.save(update_fields=["coupon", "list_price_paise", "amount_paise"])
                else:
                    if not current:
                        amount, coupon = price_and_coupon(track, code, lock=True)
                        if amount and not enabled:
                            raise ValueError("Online payments are not available yet. Please try again later.")
                        if amount and amount < 100:
                            raise ValueError("The remaining amount must be at least ₹1 or fully discounted.")
                        current = InternshipPayment.objects.create(
                            student=request.user, track=track, coupon=coupon,
                            list_price_paise=track.enrollment_price_inr*100, amount_paise=amount,
                            is_test=track.is_test, status="PENDING")
                    if not current.amount_paise:
                        current.status = "REDEEMED"
                        current.paid_at = timezone.now()
                        current.save(update_fields=["status", "paid_at"])
                        return redirect("academy:internship_workspace", slug=slug) if fulfill(current) else redirect("academy:internship_checkout", slug=slug)
                    if not enabled:
                        raise ValueError("Online payments are not available yet.")
                    if not current.order_id:
                        result = api_request("POST", "/orders", json={"amount": current.amount_paise, "currency": "INR",
                            "receipt": f"KA-ADMISSION-{current.pk}", "notes": {"admission_id": str(current.pk)}})
                        order_id = result.get("id", "")
                        if not ID_PATTERN.fullmatch(order_id) or result.get("amount") != current.amount_paise or result.get("currency") != "INR":
                            raise ValueError("Unexpected payment order response. Please retry.")
                        current.order_id = order_id
                        current.save(update_fields=["order_id"])
            return redirect("academy:internship_checkout", slug=slug)
        except ValueError as exc:
            error = str(exc)
        except (requests.RequestException, KeyError):
            error = "Payment service unavailable. If you were charged, contact support before retrying."
        current = active_payment(request.user, track)

    total = current.amount_paise if current else (preview_total if preview_total is not None else track.enrollment_price_inr * 100)
    list_price = current.list_price_paise if current else track.enrollment_price_inr * 100
    options = None
    if current and current.order_id and current.status == "PENDING" and enabled:
        options = {"key": settings.RAZORPAY_KEY_ID, "amount": current.amount_paise, "currency": "INR",
            "name": settings.SITE_BRAND_NAME, "description": f"{track.title} — {track.duration_weeks} weeks",
            "order_id": current.order_id, "theme": {"color": "#0B192C"}}
    return render(request, "academy/internship_checkout.html", {"track": track, "payment": current,
        "list_price": Decimal(list_price)/100, "total": Decimal(total)/100, "discount": Decimal(list_price-total)/100,
        "code": code, "error": error, "available": enabled, "checkout_options": options})

@login_required
@require_POST
def confirm(request, slug):
    track = track_for(request.user, slug)
    order_id = request.POST.get("razorpay_order_id", "")
    payment = get_object_or_404(InternshipPayment, student=request.user, track=track, order_id=order_id)
    pid = request.POST.get("razorpay_payment_id", "")
    signature = request.POST.get("razorpay_signature", "")
    if not available(payment.is_test) or not payment.order_id or order_id != payment.order_id or not ID_PATTERN.fullmatch(pid):
        return JsonResponse({"success": False, "error": "Invalid payment response."}, status=400)
    expected = hmac.new(settings.RAZORPAY_KEY_SECRET.encode(), f"{payment.order_id}|{pid}".encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, signature):
        return JsonResponse({"success": False, "error": "Invalid payment signature."}, status=400)
    try:
        entity = api_request("GET", "/payments/" + pid)
    except requests.RequestException:
        return JsonResponse({"success": False, "error": "Payment status not available yet. Do not pay again if charged."}, status=503)
    with transaction.atomic():
        get_user_model().objects.select_for_update().get(pk=request.user.pk)
        payment = InternshipPayment.objects.select_for_update().get(pk=payment.pk)
        if not apply_capture(payment, entity):
            return JsonResponse({"success": False, "error": "Payment is not captured yet."}, status=409)
    return JsonResponse({"success": True, "redirect": reverse("academy:internship_workspace", args=[slug])})

def process_webhook(event, data):
    """The shared webhook verifies the signature before invoking this handler."""
    if event == "payment.captured":
        entity = data.get("payload", {}).get("payment", {}).get("entity", {})
        order_id = entity.get("order_id")
        if order_id:
            payment = InternshipPayment.objects.filter(order_id=order_id).first()
            if payment and available(payment.is_test):
                get_user_model().objects.select_for_update().get(pk=payment.student_id)
                payment = InternshipPayment.objects.select_for_update().get(pk=payment.pk)
                apply_capture(payment, entity)
    elif event == "refund.processed":
        refund = data.get("payload", {}).get("refund", {}).get("entity", {})
        pid = refund.get("payment_id")
        if pid:
            payment = InternshipPayment.objects.select_for_update().filter(payment_id=pid, status__in=["PAID", "DUPLICATE"]).first()
            if payment and available(payment.is_test):
                # Preserve the learning record; administration reviews refunds and access.
                payment.status = "REFUNDED"
                payment.save(update_fields=["status"])
