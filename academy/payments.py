"""Server-verified Razorpay checkout for optional, eligible credentials."""
from decimal import Decimal
import hashlib
import hmac
import json
import logging
import re
import requests

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import Certificate, CertificatePayment, RedeemCode

logger = logging.getLogger(__name__)
API = "https://api.razorpay.com/v1"
ID_PATTERN = re.compile(r"^[a-zA-Z0-9_]{1,80}$")


def test_certificate(cert):
    return bool((cert.course and cert.course.is_test) or (cert.internship_enrollment and cert.internship_enrollment.track.is_test))


def certificate_unlocked(cert):
    if cert.price_inr == 0:
        return True
    return CertificatePayment.objects.filter(certificate=cert, status__in=["PAID", "REDEEMED"]).exists()


def owned_certificate(user, cert_id):
    cert = get_object_or_404(Certificate, certificate_id=cert_id, student=user)
    if test_certificate(cert) and not user.is_staff:
        raise Http404
    return cert


def configured(is_test):
    key = settings.RAZORPAY_KEY_ID
    prefix = "rzp_test_" if is_test else "rzp_live_"
    return bool(key.startswith(prefix) and settings.RAZORPAY_KEY_SECRET and settings.RAZORPAY_WEBHOOK_SECRET and (is_test or settings.KAIZEN_PAID_CERTIFICATES))


def api_request(method, endpoint, **kwargs):
    try:
        response = requests.request(method, API + endpoint, auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET), timeout=10, **kwargs)
    except requests.RequestException as exc:
        logger.warning("Razorpay API transport failure: %s", type(exc).__name__)
        raise
    if not response.ok:
        # Log only non-sensitive diagnostics, never credentials or response bodies.
        logger.warning("Razorpay API rejected %s request: HTTP %s", method, response.status_code)
    response.raise_for_status()
    return response.json()


def coupon_amount(cert, code, *, lock=False):
    """Compute the final price solely on the server, using a paise snapshot."""
    price = cert.price_inr * 100
    if not code.strip():
        return price, None
    coupons = RedeemCode.objects.select_for_update() if lock else RedeemCode.objects
    coupon = coupons.filter(code=code.strip().upper(), active=True, test_only=test_certificate(cert)).first()
    if not coupon or (coupon.expires_at and coupon.expires_at <= timezone.now()):
        raise ValueError("That redeem code is invalid or expired.")
    if coupon.usage_limit is not None and coupon.checkouts.count() + coupon.internship_checkouts.exclude(status="SUPERSEDED").count() >= coupon.usage_limit:
        raise ValueError("That redeem code has reached its usage limit.")
    if coupon.discount_value <= 0 or (coupon.discount_type == "PERCENT" and coupon.discount_value > 100):
        raise ValueError("That redeem code is not configured correctly.")
    discount = price * coupon.discount_value // 100 if coupon.discount_type == "PERCENT" else coupon.discount_value * 100
    return max(0, price - discount), coupon


@login_required
def checkout_view(request, cert_id):
    cert = owned_certificate(request.user, cert_id)
    if certificate_unlocked(cert):
        return redirect("academy:certificate_detail", cert_id=cert_id)
    payment = CertificatePayment.objects.filter(certificate=cert).first()
    is_test = test_certificate(cert)
    available = configured(is_test)
    code = request.POST.get("code", "")[:40]
    total = cert.price_inr * 100
    error = ""
    if payment:
        total = payment.amount_paise
    elif request.method == "POST" and request.POST.get("action") == "preview":
        try:
            total, _ = coupon_amount(cert, code)
        except ValueError as exc:
            error = str(exc)
    if request.method == "POST" and request.POST.get("action") == "create":
        try:
            with transaction.atomic():
                cert = Certificate.objects.select_for_update().get(pk=cert.pk)
                payment = CertificatePayment.objects.filter(certificate=cert).first()
                if not payment:
                    total, coupon = coupon_amount(cert, code, lock=True)
                    if total and not available:
                        raise ValueError("Payment is not configured for this credential yet.")
                    if total and total < 100:
                        raise ValueError("The remaining amount must be at least ₹1, or fully discounted.")
                    payment = CertificatePayment.objects.create(
                        certificate=cert, coupon=coupon, list_price_paise=cert.price_inr*100, amount_paise=total,
                        is_test=is_test, status="REDEEMED" if not total else "PENDING", paid_at=timezone.now() if not total else None)
                if payment.unlocked:
                    return redirect("academy:certificate_detail", cert_id=cert_id)
                if payment.status != "PENDING":
                    raise ValueError("Contact support for this payment.")
                total = payment.amount_paise
                if not available:
                    raise ValueError("Payment is not configured for this credential yet.")
                if not payment.order_id:
                    result = api_request("POST", "/orders", json={"amount": payment.amount_paise, "currency": "INR", "receipt": cert.certificate_id, "notes": {"certificate_id": cert.certificate_id}})
                    order_id = result.get("id", "")
                    if not ID_PATTERN.fullmatch(order_id) or result.get("amount") != payment.amount_paise or result.get("currency") != "INR":
                        raise ValueError("The payment provider returned an unexpected order.")
                    payment.order_id = order_id
                    payment.save(update_fields=["order_id"])
            return redirect("academy:certificate_checkout", cert_id=cert_id)
        except ValueError as exc:
            error = str(exc)
        except (requests.RequestException, KeyError):
            error = "Payment service unavailable. Please retry later."
        payment = CertificatePayment.objects.filter(certificate=cert).first()
    options = None
    if payment and payment.order_id and payment.status == "PENDING" and available:
        options = {"key": settings.RAZORPAY_KEY_ID, "amount": payment.amount_paise, "currency": "INR", "name": settings.SITE_BRAND_NAME, "description": "Optional certificate", "order_id": payment.order_id, "theme": {"color": "#0B192C"}}
    return render(request, "academy/certificate_checkout.html", {"cert": cert, "payment": payment, "code": code, "total": Decimal(total)/100, "discount": Decimal(cert.price_inr*100-total)/100, "error": error, "available": available, "is_test": is_test, "checkout_options": options})


def apply_captured(payment, entity):
    if entity.get("order_id") != payment.order_id or entity.get("amount") != payment.amount_paise or entity.get("currency") != "INR" or entity.get("status") != "captured":
        return False
    payment_id = entity.get("id", "")
    if not ID_PATTERN.fullmatch(payment_id):
        return False
    if entity.get("amount_refunded", 0) > 0 or payment.status == "REFUNDED":
        return False
    if payment.status == "PAID":
        return payment.payment_id == payment_id
    if payment.status != "PENDING":
        return False
    if CertificatePayment.objects.exclude(pk=payment.pk).filter(payment_id=payment_id).exists():
        return False
    payment.payment_id = payment_id
    payment.status = "PAID"
    payment.paid_at = timezone.now()
    payment.save(update_fields=["payment_id", "status", "paid_at"])
    return True


@login_required
@require_POST
def confirm_view(request, cert_id):
    cert = owned_certificate(request.user, cert_id)
    payment = get_object_or_404(CertificatePayment, certificate=cert)
    order_id = request.POST.get("razorpay_order_id", "")
    payment_id = request.POST.get("razorpay_payment_id", "")
    signature = request.POST.get("razorpay_signature", "")
    if not configured(payment.is_test) or not payment.order_id or order_id != payment.order_id or not ID_PATTERN.fullmatch(payment_id):
        return JsonResponse({"success": False, "error": "Invalid payment response."}, status=400)
    expected = hmac.new(settings.RAZORPAY_KEY_SECRET.encode(), f"{payment.order_id}|{payment_id}".encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, signature):
        return JsonResponse({"success": False, "error": "Invalid payment signature."}, status=400)
    try:
        entity = api_request("GET", "/payments/" + payment_id)
    except requests.RequestException:
        return JsonResponse({"success": False, "error": "Payment status not yet available. Refresh later."}, status=503)
    with transaction.atomic():
        payment = CertificatePayment.objects.select_for_update().get(pk=payment.pk)
        if not apply_captured(payment, entity):
            return JsonResponse({"success": False, "error": "Payment has not been captured. Refresh after confirmation."}, status=409)
    return JsonResponse({"success": True, "redirect": reverse("academy:certificate_detail", args=[cert_id])})


@csrf_exempt
@require_POST
def razorpay_webhook(request):
    secret = settings.RAZORPAY_WEBHOOK_SECRET
    if not secret:
        return JsonResponse({"error": "Webhook not configured."}, status=503)
    expected = hmac.new(secret.encode(), request.body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, request.headers.get("X-Razorpay-Signature", "")):
        return JsonResponse({"error": "Invalid signature."}, status=400)
    try:
        data = json.loads(request.body)
        entity = data.get("payload", {}).get("payment", {}).get("entity", {})
        event = data.get("event")
    except (ValueError, AttributeError):
        return JsonResponse({"error": "Invalid payload."}, status=400)
    from .internship_payments import process_webhook
    with transaction.atomic():
        process_webhook(event, data)
        if event == "payment.captured":
            payment = CertificatePayment.objects.select_for_update().filter(order_id=entity.get("order_id") or "", status__in=["PENDING", "PAID"]).first()
            if payment and configured(payment.is_test):
                apply_captured(payment, entity)
        elif event == "refund.processed":
            refund = data.get("payload", {}).get("refund", {}).get("entity", {})
            payment = CertificatePayment.objects.select_for_update().filter(payment_id=refund.get("payment_id") or "", status="PAID").first()
            if payment and configured(payment.is_test):
                # Any processed refund is reviewed by administration before the optional download is unlocked again.
                payment.status = "REFUNDED"
                payment.save(update_fields=["status"])
    return JsonResponse({"received": True})
