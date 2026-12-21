"""Structured how-to guidance for every internship day.

The roadmap stays project-based, while this module turns each assignment into
a small guided practical lesson with implementation, verification and evidence.
"""

GUIDES = {
  "setup": {
    "concepts": "Python virtual environments, Git commits, basic data structures, validation, functions and unittest.",
    "commands": "python -m venv .venv\n# Windows: .venv\\Scripts\\activate\n# macOS/Linux: source .venv/bin/activate\npython -m unittest discover -v\ngit status",
    "refs": [
      "https://docs.python.org/3/tutorial/",
      "https://git-scm.com/book/en/v2"
    ],
    "methods": [
      "Install Python and Git and verify them with python --version and git --version|Create and activate .venv, initialize Git, then add README.md and .gitignore|Run the project from a clean terminal and make the first descriptive commit",
      "Create one opportunity dictionary with title, company, deadline and status|Write a formatting function instead of printing the raw dictionary|Run the script and compare the displayed fields with the original record",
      "Write a validation function that returns clear errors for blank title or company|Normalize status with strip and lower, then allow only applied, shortlisted or closed|Call the function with at least three valid and three invalid examples",
      "Create a list containing several records and loop through it|Write filter_by_status(records, status) without changing the original list|Verify matching, non-matching and empty-list results",
      "Move input, validation, filtering and display logic into small named functions|Add docstrings, return values and an if __name__ == '__main__' entry point|Run the full workflow and check that importing the module does not start it",
      "Create unittest.TestCase tests for validation and filtering|Cover normal data, blank values, unsupported status and empty collections|Run all tests, copy the command into README and record the passing result"
    ]
  },
  "web": {
    "concepts": "Semantic HTML, CSS variables, responsive layouts, DOM events, client-side validation and accessibility.",
    "commands": "python -m http.server 8000\n# Open http://localhost:8000\n# Browser DevTools: responsive mode and Accessibility panel",
    "refs": [
      "https://developer.mozilla.org/en-US/docs/Learn_web_development",
      "https://www.w3.org/WAI/fundamentals/accessibility-intro/"
    ],
    "methods": [
      "Create index.html, opportunities.html and add-opportunity.html with header, main, nav and footer|Use real labels connected to every form control and meaningful button text|Navigate every page using only the links and confirm headings follow a logical order",
      "Define colour, spacing, radius and typography variables in :root|Create reusable card, button, field and error classes|Check that the same component looks identical on all three pages",
      "Build the list with CSS Grid or Flexbox and a mobile-first layout|Add breakpoints only when the content needs them, not for individual devices|Test at 360px and desktop width with no horizontal scrolling",
      "Add data-status attributes to cards and listen for filter changes|Toggle card visibility and count visible results|Show a clear empty state and reset option when nothing matches",
      "Use required, minlength and appropriate input types for early feedback|Display an error next to the related field and move focus to the first error|Test blank, invalid and valid submissions while noting server validation is still required",
      "Navigate the entire site with Tab, Shift+Tab, Enter and Space|Check visible focus, labels, heading order, contrast and error announcements|Save before/after screenshots and list every accessibility fix in README"
    ]
  },
  "django": {
    "concepts": "Django project structure, URL routing, views, templates, inheritance, static files and testing.",
    "commands": "python -m pip install django\npython -m django startproject config .\npython manage.py startapp opportunities\npython manage.py check\npython manage.py runserver",
    "refs": [
      "https://docs.djangoproject.com/en/stable/intro/tutorial01/",
      "https://docs.djangoproject.com/en/stable/topics/templates/"
    ],
    "methods": [
      "Create the project and opportunities app inside the existing repository|Add the app to INSTALLED_APPS and save pinned dependencies|Run Django checks and the development server before adding features",
      "Create app-level urls.py and include it from the project URL configuration|Add named routes for home and opportunity list and connect simple views|Open valid routes and one unknown route to confirm the expected 404",
      "Create templates/base.html with shared navigation and content blocks|Extend it from home and list templates and use named URL tags|Change one shared element and verify every child page updates",
      "Create app static folders and load the static tag in templates|Move CSS and JavaScript from the prototype into organized files|Reload with DevTools Network open and confirm every asset returns successfully",
      "Pass sample records in the view context and loop over them in the template|Use safe template output and an {% empty %} state|Test populated and empty context without duplicating page markup",
      "Run manage.py check and add Django TestCase route tests|Remove unused prototype files and explain the final folder layout in README|Start from a new terminal using only README instructions"
    ]
  },
  "db": {
    "concepts": "Django models, migrations, ModelForms, CRUD views, CSRF, redirects and automated tests.",
    "commands": "python manage.py makemigrations\npython manage.py migrate\npython manage.py createsuperuser\npython manage.py test",
    "refs": [
      "https://docs.djangoproject.com/en/stable/topics/db/models/",
      "https://docs.djangoproject.com/en/stable/topics/forms/modelforms/"
    ],
    "methods": [
      "Translate each required opportunity field into an appropriate model field|Add status choices, timestamps, string representation and useful constraints|Explain required, optional and indexed fields in the README",
      "Create and inspect the migration before applying it|Apply migrations, register the model in admin and create test records|Confirm a fresh database can apply all migrations without manual edits",
      "Query records in list and detail views and use get_object_or_404 for IDs|Create named detail URLs and links from each list card|Test existing, missing and malformed record URLs",
      "Create a ModelForm with an explicit fields allowlist|Handle GET and POST, validate on the server, save, then redirect after success|Test valid data, missing fields, CSRF protection and refresh after redirect",
      "Reuse the form for editing and create a separate delete-confirmation page|Allow deletion only through POST and show success feedback|Verify cancel, edit, delete and repeated-delete behaviour",
      "Write tests for create, list, detail, update, delete and invalid data|Assert database changes and response redirects, not only status codes|Run tests from a clean database and record the passing command"
    ]
  },
  "auth": {
    "concepts": "Django authentication, login protection, record ownership, authorization, dashboards and security tests.",
    "commands": "python manage.py makemigrations\npython manage.py migrate\npython manage.py test",
    "refs": [
      "https://docs.djangoproject.com/en/stable/topics/auth/default/",
      "https://docs.djangoproject.com/en/stable/topics/security/"
    ],
    "methods": [
      "Use Django authentication forms and URL patterns instead of storing passwords yourself|Add signup, login and POST-only logout, then configure redirects|Test successful login, wrong password, logout and protected-page redirect",
      "Add an owner ForeignKey to Opportunity and plan existing-row migration safely|Assign request.user in the create view instead of accepting an owner form field|Create records with two users and confirm ownership is stored correctly",
      "Filter list and detail queries by both primary key and request.user|Apply the same rule to edit and delete routes|Try another user's URLs and confirm no data or existence details are exposed",
      "Aggregate the signed-in student's counts by status|Build a dashboard with useful empty states and primary actions|Verify displayed totals using known test records",
      "Review CSRF, password validators, redirect targets and form field allowlists|Move secrets and DEBUG settings to environment variables|Run Django deployment checks and document remaining development-only settings",
      "Create two users and separate records in tests|Test anonymous access and every cross-user read/update/delete attempt|Assert forbidden actions leave the database unchanged"
    ]
  },
  "forms": {
    "concepts": "State machines, Django forms, audit history, database transactions and duplicate submission protection.",
    "commands": "python manage.py makemigrations\npython manage.py migrate\npython manage.py test",
    "refs": [
      "https://docs.djangoproject.com/en/stable/topics/forms/",
      "https://docs.djangoproject.com/en/stable/topics/db/transactions/"
    ],
    "methods": [
      "List every status and draw the permitted next transitions|Decide who may perform each transition and which are terminal|Encode the transition map in one reusable place and test the rules on paper",
      "Create a form that receives the current record and offers only permitted next states|Validate again in clean even if the UI hides invalid choices|Show a clear error and keep the original state when validation fails",
      "Create a StatusHistory model with record, old state, new state, owner and timestamp|Add and inspect a migration, then show ordered history on the detail page|Verify users can see history only for records they own",
      "Wrap record update and history creation in transaction.atomic|Force an error in a test and confirm neither change is saved|Keep the atomic section small and avoid unrelated network work inside it",
      "Use success/error messages and disable the submit button after the first click|Follow POST-redirect-GET and add server-side duplicate protection|Test double submission and browser refresh after success",
      "Test every allowed transition and representative invalid transitions|Test history creation, owner boundaries and transaction rollback|Document the workflow diagram and passing test command"
    ]
  },
  "search": {
    "concepts": "Query parameters, Django ORM Q objects, pagination, allowlisted ordering and query performance.",
    "commands": "python manage.py test\npython manage.py shell",
    "refs": [
      "https://docs.djangoproject.com/en/stable/topics/db/queries/",
      "https://docs.djangoproject.com/en/stable/topics/pagination/"
    ],
    "methods": [
      "Define q, status, order and page parameters with safe defaults|Reject or ignore status/order values outside explicit allowlists|Write example URLs and expected results before coding",
      "Start from Opportunity.objects.filter(owner=request.user)|Add title/company search with Q objects and the validated status filter|Verify combinations never return another user's records",
      "Populate controls from request.GET so filters survive reload|Build query strings for reset and filter actions|Test special characters, blank search and combined filters",
      "Pass the filtered queryset to Paginator and handle invalid page values|Preserve q, status and order in next/previous links|Test first, middle, last, empty and out-of-range pages",
      "Map public order names to fixed ORM fields instead of using raw input|Add deadline and created-date ordering with visible direction|Test stable ordering when two records share the same value",
      "Create enough test records for multiple pages|Assert result counts, order and owner isolation|Inspect query count and remove repeated queries with select_related only where useful"
    ]
  },
  "api": {
    "concepts": "JSON contracts, authentication, validation, HTTP status codes, fetch and safe DOM updates.",
    "commands": "python manage.py test\n# Browser DevTools: Network and Console panels",
    "refs": [
      "https://docs.djangoproject.com/en/stable/ref/request-response/#jsonresponse-objects",
      "https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch"
    ],
    "methods": [
      "Write endpoints, methods, fields, success bodies and error bodies before implementation|Define authentication and ownership rules for every endpoint|Store example requests and responses in README",
      "Return JsonResponse data only from request.user-owned querysets|Use consistent keys and correct 404 handling for missing/not-owned records|Test response schema and content type",
      "Decode JSON inside error handling and reject unknown or missing fields|Use forms or explicit validators before database writes|Return useful 400, 401/403 and 404 responses without stack traces",
      "Fetch the list from JavaScript and render it using textContent|Show loading, empty, success and error states|Keep a normal server-rendered or form fallback for the main workflow",
      "Handle non-2xx responses, invalid JSON, expired sessions and offline requests|Never insert external strings with innerHTML|Use DevTools to simulate a failed request and verify recovery",
      "Test methods, authentication, validation, schema and ownership|Include valid and malformed JSON plus cross-user attempts|Run request-level tests and document curl or fetch examples"
    ]
  },
  "testing": {
    "concepts": "Test planning, Django tests, security review, accessibility and user acceptance.",
    "commands": "python manage.py check\npython manage.py test -v 2\npython manage.py check --deploy",
    "refs": [
      "https://docs.djangoproject.com/en/stable/topics/testing/",
      "https://cheatsheetseries.owasp.org/"
    ],
    "methods": [
      "List critical user journeys and risks before writing more tests|Create success, failure and boundary cases with expected results|Map each acceptance criterion to at least one manual or automated check",
      "Test model defaults, constraints and methods plus form validation|Include blank, maximum-length, deadline and unsupported-status cases|Use factories or setup helpers instead of shared production data",
      "Test registration, login, create, search, edit and delete in sequence|Assert page content and database state after every important action|Keep focused unit tests alongside a smaller number of full journeys",
      "Review ownership, CSRF, escaping, secret handling, DEBUG and dependencies|Add a regression test for every security issue you fix|Run deployment checks and document accepted limitations",
      "Test keyboard navigation, 360px layout, long content and error recovery|Ask another person to attempt the main workflow without guidance if possible|Record problems, severity and fixes instead of only saying 'tested'",
      "Run the full suite twice from a clean state|Save exact commands, environment assumptions and results in README|Resolve flaky tests before submitting"
    ]
  },
  "automation": {
    "concepts": "Test fixtures, negative tests, GitHub Actions, migration checks and dependency hygiene.",
    "commands": "python manage.py check\npython manage.py test\npython manage.py makemigrations --check --dry-run",
    "refs": [
      "https://docs.github.com/en/actions",
      "https://docs.djangoproject.com/en/stable/topics/migrations/"
    ],
    "methods": [
      "Create reusable user and opportunity setup helpers with obviously fake data|Keep fixtures small and focused on the behavior under test|Run tests in random or varied order where supported to find hidden coupling",
      "Add anonymous, wrong-owner, invalid-form and malformed-API tests|Assert both the response and that protected data stayed unchanged|Name tests by behavior so CI failures explain the problem",
      "Create a workflow triggered for pushes and pull requests|Set up Python, install pinned dependencies and run checks/tests|Push a small branch and inspect the complete Actions log",
      "Add makemigrations --check --dry-run to CI|Create the test database from migrations instead of reusing a local file|Intentionally change a model to prove CI detects migration drift, then restore it",
      "Pin direct dependencies and document how updates are reviewed|Ensure .env, SQLite files and secrets are ignored|Search the repository history and current tree for accidental credentials",
      "Require all checks to pass and add a status badge only after it is real|Fix the first root failure rather than hiding it with continue-on-error|Document local commands that reproduce the same pipeline"
    ]
  },
  "deploy": {
    "concepts": "Production settings, PostgreSQL, static files, environment variables, health checks and smoke tests.",
    "commands": "python manage.py check --deploy\npython manage.py collectstatic --noinput\npython manage.py migrate",
    "refs": [
      "https://docs.djangoproject.com/en/stable/howto/deployment/checklist/",
      "https://render.com/docs/deploy-django"
    ],
    "methods": [
      "List required environment variables by name and keep values outside Git|Configure allowed hosts, secure cookies, DEBUG and static files for production|Run Django deployment checks and resolve applicable warnings",
      "Configure PostgreSQL through DATABASE_URL and apply migrations|Use fake test data and document backup/restore expectations|Restart locally or in staging and confirm data survives application restarts",
      "Set the build/start commands and deploy from the correct branch|Watch build and runtime logs without exposing secret values|Confirm the service reaches a healthy state before sharing the URL",
      "Use a test account to exercise signup/login, CRUD, filters and logout|Check error logs and static assets after each journey|Record results and fix every release-blocking failure",
      "Document local setup, architecture, routes, test commands and deployment|Add screenshots, known limitations and recovery steps|Ask another person to reproduce the app from the README",
      "Record a short walkthrough showing the working app and code structure|Remove real personal data and secrets from the demo|Tag the reviewed commit and verify repository, URL and video are accessible"
    ]
  },
  "capstone": {
    "concepts": "Requirements, prioritization, integration, architecture, regression testing and project handover.",
    "commands": "python manage.py check\npython manage.py test\npython manage.py migrate --plan\ngit status",
    "refs": [
      "https://docs.github.com/en/repositories/releasing-projects-on-github",
      "https://docs.djangoproject.com/en/stable/"
    ],
    "methods": [
      "Write must-have, should-have and optional features with acceptance criteria|Compare the current app against the list and identify evidence for each item|Freeze new optional work until release-blocking gaps are closed",
      "Choose the highest-value missing feature and break it into model/view/template/test changes|Implement it through existing patterns rather than duplicating code|Verify the feature alone before running the complete suite",
      "Draw browser, URL, view/service, ORM, database and deployment relationships|Explain authentication and ownership boundaries|Add the diagram and key design decisions to project documentation",
      "Run checks, tests and migrations against a clean database|Manually retest authentication, authorization and main user journey|Fix regressions and record final results",
      "Update setup, environment variables, architecture, routes and deployment steps|Add truthful screenshots, limitations and a demonstration link|Reproduce installation in a separate folder or environment",
      "Complete the reviewer checklist and confirm every link is accessible|Create a release tag only for the exact reviewed commit|Submit repository, demo, tests and walkthrough together"
    ]
  },
  "files": {
    "concepts": "CSV export/import, upload validation, transactions, URL validation and spreadsheet-injection safety.",
    "commands": "python manage.py test\npython manage.py shell",
    "refs": [
      "https://docs.python.org/3/library/csv.html",
      "https://docs.djangoproject.com/en/stable/topics/http/file-uploads/"
    ],
    "methods": [
      "Choose only necessary export columns and define their order|Decide date, blank-value and status formats|Create expected CSV rows from sample records before coding",
      "Build an authenticated download view with Python csv.writer|Filter by request.user and send an attachment filename|Open the file in a text editor and spreadsheet to verify encoding and columns",
      "Use URLField and allow only expected HTTP/HTTPS portfolio references|Do not fetch user-provided URLs from the server|Test malformed, local-network and unusually long values",
      "Limit file size and parse a bounded number of rows into a preview|Reject unknown columns and report row-specific errors|Do not save anything during the preview step",
      "Require explicit confirmation, define duplicate behavior and use transaction.atomic|Save only validated rows owned by the signed-in user|Force one invalid row and confirm the transaction behavior matches the policy",
      "Test another user's boundaries, malformed files, duplicates and oversized input|Escape cells beginning with spreadsheet formula characters|Document limits and provide a clean sample CSV"
    ]
  },
  "dbadvanced": {
    "concepts": "Relational design, aggregation, indexes, constraints and query optimization.",
    "commands": "python manage.py shell\npython manage.py test\npython manage.py sqlmigrate opportunities 000X",
    "refs": [
      "https://docs.djangoproject.com/en/stable/topics/db/aggregation/",
      "https://docs.djangoproject.com/en/stable/topics/db/optimization/"
    ],
    "methods": [
      "Draw users, opportunities and status-history tables with keys and cardinality|Mark ownership and deletion behavior|Compare the diagram with actual models and migrations",
      "Use values and annotate Count on an owner-scoped queryset|Return zero-friendly results for statuses with no records|Compare aggregated totals with known fixtures",
      "Query upcoming non-null deadlines within a defined date window|Order predictably and show an empty state|Test past, today, future and missing deadlines",
      "Measure queries on the dashboard and identify repeated relationship lookups|Apply select_related or prefetch_related only where measurement supports it|Compare query counts and page results before and after",
      "Add constraints or indexes only for demonstrated integrity/query needs|Plan existing-data compatibility and inspect the migration SQL|Test duplicate or invalid writes at model/database boundaries",
      "Build fixtures with known counts and compare every report result|Test empty and multi-user datasets|Document schema and performance decisions"
    ]
  },
  "uxadvanced": {
    "concepts": "User flows, reusable UI, progressive enhancement, accessibility and performance.",
    "commands": "# Browser DevTools: Lighthouse, Network, Performance\npython manage.py test",
    "refs": [
      "https://www.w3.org/WAI/WCAG22/quickref/",
      "https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Performance"
    ],
    "methods": [
      "Write the first-time and returning-user paths from entry to success|Remove or combine steps that do not help the goal|Turn the final flows into a small acceptance checklist",
      "Create shared template includes for cards, fields, errors and empty states|Use consistent CSS tokens instead of page-specific inline styles|Check the components on at least three pages",
      "Choose one interaction and keep its normal form behavior as fallback|Enhance it with fetch, pending state and error recovery|Disable only the affected control and prevent duplicate actions",
      "Navigate with keyboard only and check focus order and visibility|Connect errors to fields and move focus appropriately after failure|Verify dialogs/updates have accessible names or announcements",
      "Measure large images, scripts, layout shifts and slow requests|Resize/compress assets and remove unused code before adding libraries|Compare page size and key timings before and after",
      "Test main journeys on phone and desktop plus a slow network profile|Record reproducible problems and fixes|Rerun prior acceptance checks to catch regressions"
    ]
  },
  "operations": {
    "concepts": "Health checks, structured logging, migrations, backup/restore and release recovery.",
    "commands": "python manage.py check --deploy\npython manage.py showmigrations\npython manage.py migrate --plan",
    "refs": [
      "https://docs.djangoproject.com/en/stable/howto/deployment/checklist/",
      "https://docs.djangoproject.com/en/stable/topics/logging/"
    ],
    "methods": [
      "Create a fast health endpoint that returns only readiness status|Keep it side-effect free and avoid exposing configuration|Test normal and intentionally unhealthy dependency behavior",
      "Log useful event names, severity and request context without secrets|Add exception logging around important boundaries|Trigger a safe test error and confirm the log is actionable",
      "Copy representative test data and rehearse migrations away from production|Review migration operations and plan rollback compatibility|Record pre/post counts and expected schema changes",
      "Create a backup of a test database and restore into a different database|Verify table and record counts plus a main user journey|Write exact recovery commands without embedding credentials",
      "Define pre-release, deploy, smoke-test and rollback steps with owners|Include environment checks and failure stopping points|Use the checklist for one staging release and revise unclear steps",
      "Simulate malformed input and a temporary dependency failure in tests|Confirm users receive safe messages and logs retain diagnostics|Document which failures retry and which require operator action"
    ]
  }
}


def build_guided_instructions(week_key, day_number, title, assignment):
    guide = GUIDES[week_key]
    method = guide["methods"][day_number - 1]
    steps = "\n".join(
        f"{number}. {step.strip()}"
        for number, step in enumerate(method.split("|"), 1)
    )
    references = "\n".join(f"- {url}" for url in guide["refs"])
    return f"""TODAY'S OUTCOME
{assignment}

BEFORE YOU START
Know or review: {guide["concepts"]}
Suggested working time: 60–120 minutes. Take longer when the tests or checks are not passing.

HOW TO COMPLETE IT
{steps}

USEFUL COMMANDS
{guide["commands"]}

VERIFY YOUR WORK
- Run the relevant page, script or automated tests.
- Test one normal case, one invalid case and one empty/boundary case.
- Read errors and fix the cause; do not mark the task complete only because code was written.
- Check git diff and make one descriptive commit for today's work.

EVIDENCE TO KEEP
- Changed source files committed to GitHub.
- Terminal output or screenshot showing the feature/check working.
- A short README note: what you built, how to run it and what you tested.

OFFICIAL REFERENCES
{references}

COMPLETION CHECK
You can explain the code, reproduce the result from a clean start, and show the evidence above."""
