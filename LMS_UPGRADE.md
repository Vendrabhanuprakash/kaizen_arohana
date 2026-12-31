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

## Internship checkout
- The public catalogue lists a single Python Full Stack internship. Apply → choose 8/12/16 weeks → dedicated checkout.
- New independent internship applicants see a one-time admission fee of ₹50/₹100/₹150 respectively; the completion certificate is included. Existing enrollments and previously promised free credentials are not retroactively charged.
- New enrollment/offer letter is created only upon verified captured payment or a valid 100% redeem code. The separate self-paced Python Course stays free.
- The staff-only Test Internship offers a direct workspace test or a checkout test. Use TEST50/TEST100 for test-only discounts, or a staff-only test-phase gateway.
- Admin → Redeem codes → Add. Set code, fixed INR or percentage, positive discount, active status, optional expiry and use limit. Leave "test only" checked for internal tests; uncheck it for public offers. A pending order reserves limited usage; administration reviews abandoned orders and refunds.
- Admin → Internship payments shows the checkout status, amount, order and payment identifiers.

## Razorpay setup
Online payments are disabled by default until the merchant is ready. A valid admin-created 100% code can still be redeemed with no charge.
Configure Render environment variables (do not commit secrets):
- RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET and RAZORPAY_WEBHOOK_SECRET (matching environment).
- Webhook URL: https://kaizen-arohana.onrender.com/payments/webhook/
- Events: payment.captured and refund.processed. Configure automatic capture.
- Use test credentials first with the staff-only test internship. Verify test payment, cancel, reject, webhook retries and refund handling.
- Once merchant setup and fee eligibility/disclosures are verified, use live keys and KAIZEN_PAID_INTERNSHIPS=true. Do not enable paid admissions for institutional internships promised or required to be free.
- Keep KAIZEN_PAID_CERTIFICATES=false: admission includes the certificate. Historical disclosed credential prices are preserved.
- Unit tests mock provider responses; they are not a live merchant transaction.

Offer letters and certificates have fixed A4 PDF previews and direct downloads. The same generated PDF is displayed and saved.

## Deployment checklist
- Use a persistent database configured through DATABASE_URL and a strong secret SECRET_KEY, with DEBUG=False.
- Backup database before deploying and confirm all migrations succeed. Render runs the provided build script.
- Verify public catalog, login, student workspace, staff review, print preview, and certificate verification.

## Interactive course journeys

The five public courses have 47 original formative activities covering the existing lessons, with a single cumulative project per course. Activities include exact-output prediction, decision scenarios, and ordering exercises. They are checked server-side, store a student's practice attempts/results separately, and do not change existing certificate requirements or erase historic progress. Opening a course resumes the first unfinished lesson or assessment.

The course workspace includes a per-course draft saved locally on the current device, browser-isolated HTML previews, and a read-only SQLite query lab using disposable synthetic records. Database schema/UPDATE/DELETE exercises should be completed locally as instructed.

As in Mock149, optional Python and Java execution delegates to an external isolated provider only:
- Set `SANDBOX_PROVIDER=judge0`, `JUDGE0_API_URL` and, if required, `JUDGE0_API_KEY`, or `SANDBOX_PROVIDER=piston` and `PISTON_API_URL`.
- Use a trusted private sandbox with network access disabled and enforced CPU, memory, and usage limits. Use the provider's supported runtime versions and verify Java/Python compilation and error handling before enabling publicly.
- If unconfigured, the lesson workspace offers drafting and copying, without falsely advertising a working Run button. Python/Java source is never executed inside Django.
- No student code should contain personal data, credentials or other sensitive information.

### Internship learning journey
The two public internship programs (8, 12 and 16 weeks each) retain their
existing milestones, enrollment fees, project choices, recorded progress,
weekly staff review and capstone requirements. Each of 32 distinct topic
weeks has six day-specific formative checkpoints (192 total), mixing
decision exercises, predicted outputs and ordered workflows. Daily missions
connect previous and next tasks to the weekly deliverable and selected
project model. Answers are checked on the server; existing passed checks
remain valid. Completing a daily task opens the following day, and resuming
does not block teaching days while a weekly submission awaits review.
Public program pages expose the duration-specific roadmap. No migration
or external execution service is required.
