# Kaizen Arohana LMS upgrade

## Development release
- Public catalog: Python Course and Python Full Stack (8/12/16 weeks).
- Staff-only items: Test Course (two lessons and a quiz) and Test Internship (two daily tasks and weekly submission).
- Initial catalog sync archives prior listings, not enrollment or course progress records. Existing free credentials remain free.
- Internship progress: daily tasks, weekly repository and summary submission, admin review, final capstone and credential. Full tracks require completion through the advertised end date.
- The original web-server Python executor is disabled. Students can run examples locally.
- Certificate downloads are owner-only; verification is separate; test certificates are watermarked.

## Run locally
Activate a virtual environment, install requirements, and set DEBUG=True in your local environment (never on Render), then:
```sh
python manage.py migrate
python manage.py seed_academy
python manage.py collectstatic --noinput
python manage.py test academy
python manage.py runserver
```

## Staff test checkout
Use a staff account and complete the Test Course or Test Internship. The test certificate price is ₹50 (test mode only). Test coupons TEST50 and TEST100 apply a 50% or 100% discount. A 100% code can test unlocking without external checkout.

For actual Razorpay test checkout, configure these environment variables in Render (do not commit or share values):
- RAZORPAY_KEY_ID: Razorpay test key ID
- RAZORPAY_KEY_SECRET: matching test key secret
- RAZORPAY_WEBHOOK_SECRET: secret for the test webhook endpoint
- Webhook endpoint: https://kaizen-arohana.onrender.com/payments/webhook/
- Subscribe to payment.captured and refund.processed; configure automatic capture in Razorpay.

Verify test success, cancellation, failure, webhook retries, refund status, and payment amount reconciliation in Razorpay before live use. Unit tests mock provider responses; they do not imply actual merchant activation or a real transaction.

Real-money mode is OFF by default. Price suggestions are ₹50/₹100/₹150 by duration. Only enable paid_certificate_enabled for future enrollments in a separately disclosed, eligible optional paid credential. Never charge for promised-free certificates, internships or credentials that must remain free. Check eligibility/merchant requirements and disclose price before registration. After approval and real test verification, configure live credentials and KAIZEN_PAID_CERTIFICATES=true; do not reuse test webhooks or credentials. Existing enrollments and certificates retain their recorded free or disclosed price.

Admin → Redeem codes supports percentage/fixed discounts, expiry, usage limit, test-only flag. A pending checkout reserves its redeem code usage to prevent concurrent over-redemption. Contact admin for refund/abandoned order reconciliation.

## Deployment checklist
- Use a persistent database configured through DATABASE_URL and a strong secret SECRET_KEY, with DEBUG=False.
- Backup database before deploying and confirm all migrations succeed. Render runs the provided build script.
- Verify public catalog, login, student workspace, staff review, print preview, and certificate verification.
