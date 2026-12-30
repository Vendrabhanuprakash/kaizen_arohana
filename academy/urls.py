from django.urls import path
from . import views, payments, credential_pdfs, internship_payments, public_pages, student_tools

app_name = "academy"

urlpatterns = [
    path("robots.txt", public_pages.robots, name="robots"),
    path("sitemap.xml", public_pages.sitemap, name="sitemap"),
    path("", views.home_view, name="home"),
    path("career-planner/", student_tools.pathway, name="pathway"),
    path("coding-lab/", student_tools.compiler, name="compiler"),
    path("dashboard/", views.dashboard_view, name="dashboard"),
    # Self-Paced Courses (Modules + Section Quiz)
    path("courses/", views.course_list_view, name="course_list"),
    path("courses/run-code/", views.run_code_view, name="run_code"),
    path("programs/courses/<slug:course_slug>/", public_pages.course_overview, name="course_overview"),
    path("courses/<slug:course_slug>/", views.course_detail_view, name="course_detail"),
    path("courses/<slug:course_slug>/<slug:lesson_slug>/", views.lesson_detail_view, name="lesson_detail"),
    path("courses/<slug:course_slug>/section/<int:section_id>/quiz/", views.section_quiz_view, name="section_quiz"),
    # Internships (EduSkills-style Weekly Timeline + Final Capstone Submission)
    path("internships/", views.internship_list_view, name="internship_list"),
    path("internships/<slug:program>/overview/", public_pages.internship_overview, name="internship_overview"),
    path("internships/<slug:program>/apply/", views.internship_apply_view, name="internship_apply"),
    path("internships/<slug:slug>/enroll/", views.internship_enroll_view, name="internship_enroll"),
    path("internships/<slug:slug>/checkout/", internship_payments.checkout, name="internship_checkout"),
    path("internships/<slug:slug>/confirm-payment/", internship_payments.confirm, name="internship_payment_confirm"),
    path("internships/<slug:slug>/workspace/", views.internship_workspace_view, name="internship_workspace"),
    path("internships/<slug:slug>/starter-kit/", views.internship_starter_kit_view, name="internship_starter_kit"),
    path("internships/<slug:slug>/offer-letter/pdf/", credential_pdfs.offer_document, name="offer_document"),
    path("internships/<slug:slug>/offer-letter/", views.offer_letter_view, name="offer_letter"),
    # Credentials & Verification
    path("payments/webhook/", payments.razorpay_webhook, name="razorpay_webhook"),
    path("certificate/<str:cert_id>/checkout/", payments.checkout_view, name="certificate_checkout"),
    path("certificate/<str:cert_id>/confirm/", payments.confirm_view, name="certificate_payment_confirm"),
    path("certificate/<str:cert_id>/pdf/", credential_pdfs.certificate_document, name="certificate_document"),
    path("certificate/<str:cert_id>/", views.certificate_view, name="certificate_detail"),
    path("verify/", views.verify_certificate_view, name="verify_certificate"),
]

