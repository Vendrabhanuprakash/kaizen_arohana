"""A fixed PDF is the single source of truth for both preview and download."""
from io import BytesIO
from xml.sax.saxutils import escape

import qrcode
from reportlab.lib.colors import HexColor, Color, white
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.clickjacking import xframe_options_sameorigin
from .models import InternshipEnrollment
from .payments import owned_certificate, test_certificate, certificate_unlocked

NAVY = HexColor("#0B192C")
GOLD = HexColor("#A88019")
PALE = HexColor("#F8F5F0")
INK = HexColor("#172A42")
MUTED = HexColor("#536276")


def plain(value):
    return escape(str(value or ""))


def date_text(value):
    if hasattr(value, "hour"):
        value = timezone.localtime(value)
    return value.strftime("%d %B %Y")


def para(c, text, x, top, width, *, size=12, leading=None, color=INK, font="Helvetica", center=False):
    style = ParagraphStyle("credential", fontName=font, fontSize=size, leading=leading or size*1.4,
        textColor=color, alignment=TA_CENTER if center else TA_LEFT, spaceBefore=0, spaceAfter=0, splitLongWords=True)
    p = Paragraph(text, style)
    _, height = p.wrap(width, 1000)
    p.drawOn(c, x, top-height)
    return top-height


def qr(c, link, x, y, size=78):
    code=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=4)
    code.add_data(link)
    code.make(fit=True)
    image=code.make_image(fill_color="#0B192C",back_color="white").convert("RGB")
    buffer=BytesIO()
    image.save(buffer,format="PNG")
    buffer.seek(0)
    c.drawImage(ImageReader(buffer),x,y,width=size,height=size)
    c.linkURL(link,(x,y,x+size,y+size),relative=0,thickness=0)


def sheet(c, width, height):
    c.setFillColor(PALE)
    c.rect(0,0,width,height,fill=1,stroke=0)
    c.setStrokeColor(NAVY)
    c.setLineWidth(3)
    c.rect(20,20,width-40,height-40,fill=0,stroke=1)
    c.setStrokeColor(GOLD)
    c.setLineWidth(.8)
    c.rect(27,27,width-54,height-54,fill=0,stroke=1)


def centered(c, text, y, font, size, color=NAVY):
    c.setFillColor(color)
    c.setFont(font,size)
    c.drawCentredString(c._pagesize[0]/2,y,text)


def certificate_pdf(cert, verify_url):
    stream=BytesIO()
    size=landscape(A4)
    w,h=size
    c=canvas.Canvas(stream,pagesize=size,invariant=1)
    c.setTitle("Certificate - "+cert.certificate_id)
    c.setAuthor(settings.SITE_BRAND_NAME)
    sheet(c,w,h)
    centered(c,settings.SITE_BRAND_NAME.upper(),h-72,"Helvetica-Bold",13,GOLD)
    centered(c,"ENGINEERING ACADEMY",h-92,"Helvetica",9,MUTED)
    if test_certificate(cert):
        centered(c,"TEST ONLY - NOT A VALID CREDENTIAL",h-115,"Helvetica-Bold",10,HexColor("#AB342C"))
    title="Certificate of Course Completion" if cert.cert_type=="COURSE" else "Certificate of Internship Completion"
    centered(c,title,h-160,"Times-Bold",33)
    centered(c,"This is to certify that",h-200,"Helvetica",13,MUTED)
    profile=cert.student.profile
    y=para(c,plain(profile.full_name),75,h-215,w-150,size=27,leading=32,font="Times-Bold",center=True,color=NAVY)
    meta=" | ".join(str(x) for x in [profile.branch,profile.college_name] if x)
    y=para(c,plain(meta),80,y-8,w-160,size=10.5,leading=14,center=True,color=MUTED)
    if cert.cert_type=="COURSE":
        statement=f"has successfully completed <b>{plain(cert.course.title)}</b> and passed its required assessments."
    else:
        e=cert.internship_enrollment
        statement=f"has successfully completed the <b>{e.track.duration_weeks}-week {plain(e.track.title)}</b> project internship from <b>{date_text(e.start_date)}</b> to <b>{date_text(e.end_date)}</b>."
    para(c,statement,95,y-22,w-190,size=14,leading=20,center=True)
    c.setStrokeColor(GOLD);c.setLineWidth(.8);c.line(60,138,w-60,138)
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",11);c.drawString(64,110,cert.certificate_id)
    c.setFillColor(MUTED);c.setFont("Helvetica",10);c.drawString(64,92,"Issued: "+date_text(cert.issued_at))
    para(c,"Verify online: "+plain(verify_url),64,77,w-250,size=9,color=MUTED)
    qr(c,verify_url,w-145,48,86)
    c.setFillColor(MUTED);c.setFont("Helvetica",8);c.drawCentredString(w-102,40,"Scan to verify")
    c.showPage();c.save();stream.seek(0)
    return stream


def offer_pdf(e, verify_url):
    stream=BytesIO()
    w,h=A4
    c=canvas.Canvas(stream,pagesize=A4,invariant=1)
    c.setTitle("Internship Offer Letter - "+e.intern_id)
    c.setAuthor(settings.SITE_BRAND_NAME)
    sheet(c,w,h)
    c.setFillColor(NAVY);c.rect(32,h-122,w-64,90,fill=1,stroke=0)
    c.setFillColor(white);c.setFont("Times-Bold",25);c.drawString(50,h-76,settings.SITE_BRAND_NAME)
    c.setFillColor(HexColor("#E0BA4E"));c.setFont("Helvetica",10);c.drawString(51,h-97,"ENGINEERING ACADEMY | PROJECT INTERNSHIPS")
    if e.track.is_test:
        centered(c,"TEST ONLY - NOT A VALID OFFER",h-141,"Helvetica-Bold",10,HexColor("#AB342C"))
    centered(c,"INTERNSHIP OFFER LETTER",h-177,"Times-Bold",21)
    c.setFillColor(MUTED);c.setFont("Helvetica",10);c.drawString(51,h-205,"Intern ID: "+e.intern_id)
    c.drawRightString(w-51,h-205,"Date: "+date_text(e.enrolled_at))
    c.setStrokeColor(GOLD);c.line(51,h-217,w-51,h-217)
    profile=e.student.profile
    x=51;width=w-102
    y=para(c,"<b>To</b><br/><b>"+plain(profile.full_name)+"</b><br/>Roll / Hall Ticket: "+plain(profile.roll_number)+"<br/>Department: "+plain(profile.branch)+"<br/>"+plain(profile.college_name),x,h-237,width,size=11,leading=14)
    y=para(c,"<b>Subject: Virtual Project Internship in "+plain(e.track.domain)+"</b>",x,y-18,width,size=11,leading=15)
    y=para(c,"Dear "+plain(profile.full_name)+",",x,y-16,width,size=11)
    y=para(c,f"We are pleased to offer you a <b>{e.track.duration_weeks}-week {plain(e.track.title)}</b> virtual project internship with {plain(settings.SITE_BRAND_NAME)}, commencing on <b>{date_text(e.start_date)}</b> and ending on <b>{date_text(e.end_date)}</b>.",x,y-11,width,size=11,leading=16)
    y=para(c,"You will develop an original software project through daily practical tasks, weekly GitHub submissions and review. Complete the required work and internship period, and submit the final repository, hosted demonstration and walkthrough for assessment. A completion certificate is issued after the requirements are approved.",x,y-12,width,size=11,leading=16)
    if e.certificate_price_inr:
        y=para(c,f"Optional certificate price disclosed at enrollment: INR {e.certificate_price_inr}. Applicable redeem codes may be used.",x,y-12,width,size=10,leading=14,color=MUTED)
    y=para(c,"We look forward to your participation.",x,y-14,width,size=11)
    c.setStrokeColor(GOLD);c.line(51,157,w-51,157)
    c.setFillColor(NAVY);c.setFont("Helvetica-Bold",11);c.drawString(51,134,"Program Administration")
    c.setFillColor(MUTED);c.setFont("Helvetica",10);c.drawString(51,117,settings.SITE_BRAND_NAME)
    para(c,"Verify online: "+plain(verify_url),51,98,w-215,size=9,color=MUTED)
    qr(c,verify_url,w-144,50,86)
    c.setFillColor(MUTED);c.setFont("Helvetica",8);c.drawCentredString(w-101,41,"Scan to verify")
    c.showPage();c.save();stream.seek(0)
    return stream


def response_pdf(stream, filename, request):
    response=FileResponse(stream,content_type="application/pdf",as_attachment=request.GET.get("download")=="1",filename=filename)
    response["Cache-Control"]="private, no-store"
    return response


@login_required
@xframe_options_sameorigin
def certificate_document(request, cert_id):
    cert=owned_certificate(request.user,cert_id)
    if not certificate_unlocked(cert):
        return redirect("academy:certificate_checkout",cert_id=cert_id)
    link=request.build_absolute_uri(reverse("academy:verify_certificate")+"?id="+cert.certificate_id)
    return response_pdf(certificate_pdf(cert,link),cert.certificate_id+".pdf",request)


@login_required
@xframe_options_sameorigin
def offer_document(request, slug):
    e=get_object_or_404(InternshipEnrollment.objects.select_related("track","student__profile"),student=request.user,track__slug=slug)
    if e.track.is_test and not request.user.is_staff:
        raise Http404
    link=request.build_absolute_uri(reverse("academy:verify_certificate")+"?id="+e.intern_id)
    return response_pdf(offer_pdf(e,link),e.intern_id+"-offer-letter.pdf",request)
