"""Beginner support content for project internships."""

PROJECT_CHOICES = {
    "OPPORTUNITY": {
        "title": "Opportunity Tracker",
        "summary": "Track jobs and internships, deadlines and application status.",
        "model": "Opportunity",
        "fields": ["title", "company", "deadline", "status"],
    },
    "EXPENSE": {
        "title": "Expense Tracker",
        "summary": "Record income and expenses, categories, dates and totals.",
        "model": "Transaction",
        "fields": ["title", "amount", "category", "date"],
    },
    "LIBRARY": {
        "title": "Library Management",
        "summary": "Manage books, borrowers, issue dates and return status.",
        "model": "Book",
        "fields": ["title", "author", "borrower", "status"],
    },
    "PLACEMENT": {
        "title": "Placement Preparation Tracker",
        "summary": "Track topics, practice attempts, scores and revision status.",
        "model": "PracticeItem",
        "fields": ["topic", "category", "score", "status"],
    },
}

GENAI_PROJECT_CHOICES = {
    "AI_CHATBOT": {
        "title": "Student Support Chatbot",
        "summary": "Answer approved student questions with safe limits and clear fallback responses.",
        "model": "ChatSession",
        "fields": ["user_message", "assistant_reply", "created_at"],
    },
    "RESUME_AI": {
        "title": "AI Resume Analyser",
        "summary": "Compare a resume with a job description and provide evidence-based improvement guidance.",
        "model": "ResumeAnalysis",
        "fields": ["resume_text", "job_description", "result", "created_at"],
    },
    "DOC_QA": {
        "title": "Document Question Answering",
        "summary": "Answer questions from uploaded documents with page references and honest no-answer behaviour.",
        "model": "Document",
        "fields": ["title", "content", "source", "created_at"],
    },
    "STUDY_AI": {
        "title": "AI Study Assistant",
        "summary": "Create summaries, practice questions and revision guidance from student-provided material.",
        "model": "StudyMaterial",
        "fields": ["title", "content", "summary", "created_at"],
    },
}


def project_choices_for(track):
    if track.slug.startswith("generative-ai-"):
        return GENAI_PROJECT_CHOICES
    return PROJECT_CHOICES

READINESS_QUESTIONS = [
    {
        "id": "r1", "question": "Where should you run a command such as python --version?",
        "options": [("a", "In the terminal"), ("b", "Inside an image editor"), ("c", "In a CSS file")], "answer": "a",
    },
    {
        "id": "r2", "question": "Why is a virtual environment used?",
        "options": [("a", "To isolate project packages"), ("b", "To publish a website"), ("c", "To rename Python")], "answer": "a",
    },
    {
        "id": "r3", "question": "What does a Git commit represent?",
        "options": [("a", "A saved project change with a message"), ("b", "A deleted repository"), ("c", "A browser tab")], "answer": "a",
    },
    {
        "id": "r4", "question": "Which HTML element connects text to a form field?",
        "options": [("a", "label"), ("b", "canvas"), ("c", "script")], "answer": "a",
    },
    {
        "id": "r5", "question": "What should you do first when an error appears?",
        "options": [("a", "Read the full error and identify its source"), ("b", "Delete the project"), ("c", "Hide the error")], "answer": "a",
    },
]

RUBRIC = [
    ("Working feature", 30, "Required behaviour works, including invalid and empty cases."),
    ("Code quality", 20, "Readable names, small functions, reusable structure and no copied unexplained code."),
    ("Tests and verification", 15, "Relevant automated/manual checks are included and pass."),
    ("Git history", 10, "Regular descriptive commits show the student's own progress."),
    ("README and reproducibility", 10, "A reviewer can install, run and test the project from the documentation."),
    ("Security and ownership", 10, "Secrets are excluded and users cannot access another user's data."),
    ("Explanation", 5, "Student can explain the design, decisions and limitations."),
]

MICRO_LEARNING = {
    "setup": ("A small contact dictionary validated by a function.", "Create and validate one book record before applying the pattern to opportunities."),
    "web": ("A responsive profile card with a labelled form.", "Build one accessible static record card before styling the complete list."),
    "django": ("A two-page notes app using named routes and one base template.", "Create one route, view and template before moving the full prototype."),
    "db": ("A Book model with a ModelForm and list/create views.", "Build create and list for one simple model before completing all CRUD operations."),
    "auth": ("A private Notes list filtered by request.user.", "Create two test users and prove one cannot open the other's record."),
    "forms": ("A three-state task workflow with a recorded change history.", "Write the allowed transitions on paper and test one valid and invalid change."),
    "search": ("A title search using one q query parameter.", "Filter a five-record sample before adding pagination and ordering."),
    "api": ("A JSON endpoint returning two safe fields.", "Fetch one endpoint and render one value with textContent."),
    "testing": ("A form test for valid and missing input.", "Write one failing test first, then make the smallest code change that passes."),
    "automation": ("A workflow that runs django check and one test.", "Run the same three CI commands locally before committing the workflow."),
    "deploy": ("A health endpoint and environment-based DEBUG setting.", "Run deployment checks locally and fix one warning at a time."),
    "capstone": ("A release checklist tied to measurable acceptance criteria.", "Choose one unfinished must-have feature and prove it works end to end."),
    "files": ("A two-column CSV export for fake records.", "Export two owned rows and confirm no other user's row appears."),
    "dbadvanced": ("A grouped count by status for one user.", "Calculate expected totals manually, then compare them with ORM aggregation."),
    "uxadvanced": ("A form that works normally and is enhanced with fetch.", "Complete one workflow using only keyboard controls before changing its styling."),
    "operations": ("A fast /health/ response plus a safe error log.", "Back up and restore test data before documenting the production procedure."),
}

COMMON_ERRORS = {
    "setup": [("python is not recognized", "Install Python, enable Add Python to PATH, reopen the terminal and retry python --version."), ("venv will not activate", "Use the command for your operating system and allow local scripts only when required."), ("Git tracks .venv or secrets", "Add them to .gitignore before committing and remove already tracked files from the index.")],
    "web": [("CSS does not load", "Check the filename, relative path and browser Network panel."), ("Filter does nothing", "Confirm the script loads after the HTML and the event listener targets the correct element."), ("Mobile page scrolls sideways", "Inspect fixed widths and use max-width:100% plus a wrapping Grid/Flex layout.")],
    "django": [("TemplateDoesNotExist", "Check the template folder, app registration and exact render path."), ("NoReverseMatch", "Check the URL name, namespace and required arguments."), ("Static CSS is missing", "Load static, use the static tag and verify the asset returns 200 in Network.")],
    "db": [("no such table or missing relation", "Create and apply migrations for the active environment."), ("CSRF verification failed", "Keep the csrf_token inside every internal POST form."), ("Form is always invalid", "Display form.errors and compare submitted names with the ModelForm fields.")],
    "auth": [("Login redirects repeatedly", "Check LOGIN_URL and that the user is active and authenticated."), ("Another user's record is visible", "Filter every queryset by request.user, including detail/edit/delete."), ("Password validation fails", "Display validator messages and use a development password that satisfies the configured rules.")],
    "forms": [("Invalid transition is accepted", "Validate transitions on the server using the current database state."), ("History exists but status did not change", "Save both operations inside one transaction."), ("Double submission creates duplicates", "Use POST-redirect-GET and a database uniqueness/idempotency rule.")],
    "search": [("Filters disappear on next page", "Preserve all active query parameters in pagination links."), ("Unsafe ordering field", "Map public options to an allowlist of model fields."), ("Search leaks records", "Begin with the owner-scoped queryset before applying Q filters.")],
    "api": [("fetch receives HTML instead of JSON", "Inspect status/content-type; authentication or CSRF may have redirected the request."), ("JSON parsing fails", "Handle malformed bodies and return a consistent 400 JSON response."), ("Unsafe HTML appears", "Render external strings with textContent, not innerHTML.")],
    "testing": [("Test passes alone but fails in suite", "Remove shared state and create data in each test setup."), ("Expected redirect differs", "Inspect status and Location, then assert the named route."), ("Deployment check warnings", "Fix production-relevant settings while keeping secrets in environment variables.")],
    "automation": [("CI cannot import Django", "Install the pinned requirements before running checks."), ("Migration drift failure", "Create and commit the missing migration after reviewing it."), ("Works locally but not in CI", "Match Python version, environment variables and commands.")],
    "deploy": [("Application failed to start", "Read the first runtime error and verify start command, dependencies and environment variables."), ("Static files return 404", "Run collectstatic and configure the production static-file middleware/service."), ("Database data disappears", "Use the configured PostgreSQL database, not an ephemeral local SQLite file.")],
    "capstone": [("Fresh setup fails", "Reproduce installation in a clean environment and update missing README steps."), ("Demo differs from repository", "Deploy the exact reviewed commit and record its identifier."), ("Feature works only for one user", "Retest anonymous and second-user authorization boundaries.")],
    "files": [("Spreadsheet interprets a cell as a formula", "Escape values beginning with =, +, - or @ before export."), ("Import partially saves", "Validate first and save confirmed rows inside a transaction."), ("Upload is too large", "Apply file-size and row-count limits before parsing.")],
    "dbadvanced": [("Counts include every user", "Scope the queryset by owner before annotate/aggregate."), ("N+1 queries", "Measure, then use select_related or prefetch_related for accessed relationships."), ("Constraint migration fails", "Clean incompatible existing data before applying the constraint.")],
    "uxadvanced": [("Keyboard focus is invisible", "Add a high-contrast :focus-visible style and preserve logical source order."), ("Fetch enhancement breaks the form", "Keep the normal submit path and enhance only when JavaScript is available."), ("Layout shifts", "Reserve media dimensions and remove late-loading layout changes.")],
    "operations": [("Health check exposes details", "Return only a minimal status and log diagnostics privately."), ("Logs contain secrets", "Log event names and identifiers, never passwords, tokens or full personal data."), ("Rollback cannot reverse data", "Plan migration compatibility and restore only from a verified backup when needed.")],
}

CHECK_BANK = {
    "setup": [("Which file should exclude .venv and secrets?", [(".gitignore", True), ("README.md", False), ("views.py", False)]), ("Why use functions?", [("To isolate reusable logic", True), ("To hide all errors", False), ("To avoid tests", False)]), ("A useful test should include:", [("Normal and invalid cases", True), ("Only print statements", False), ("Real passwords", False)])],
    "web": [("A form field should have:", [("A connected label", True), ("Only a placeholder", False), ("No name", False)]), ("Responsive design should first prevent:", [("Horizontal overflow", True), ("Keyboard use", False), ("Readable text", False)]), ("External text should be inserted with:", [("textContent", True), ("innerHTML", False), ("eval", False)])],
    "django": [("Named URLs help by:", [("Avoiding hard-coded paths", True), ("Disabling routing", False), ("Creating databases", False)]), ("Shared page markup belongs in:", [("A base template", True), ("Every child duplicated", False), ("settings.py", False)]), ("Django check is used to:", [("Find configuration problems", True), ("Deploy automatically", False), ("Create users", False)])],
    "db": [("Model changes normally require:", [("A migration", True), ("A CSS file", False), ("A screenshot", False)]), ("Internal POST forms require:", [("CSRF protection", True), ("innerHTML", False), ("A public password", False)]), ("Deletion should normally use:", [("POST with confirmation", True), ("A plain GET link", False), ("JavaScript eval", False)])],
    "auth": [("Owner-scoped data begins with:", [("filter(owner=request.user)", True), ("all()", False), ("raw user input SQL", False)]), ("Passwords should be handled by:", [("Django authentication", True), ("A text file", False), ("README", False)]), ("Cross-user tests require:", [("At least two users", True), ("Only admin", False), ("No records", False)])],
    "forms": [("Invalid workflow transitions must be rejected:", [("On the server", True), ("Only with CSS", False), ("Only in README", False)]), ("Atomic updates ensure:", [("Related changes succeed or fail together", True), ("Faster CSS", False), ("Automatic hosting", False)]), ("POST-redirect-GET reduces:", [("Duplicate resubmission", True), ("Authentication", False), ("Testing", False)])],
    "search": [("Ordering input should be:", [("Mapped through an allowlist", True), ("Used directly", False), ("Executed as code", False)]), ("Pagination links should preserve:", [("Active filters", True), ("Passwords", False), ("CSRF tokens in URLs", False)]), ("Search must start from:", [("The owner-scoped queryset", True), ("All users' records", False), ("An external API", False)])],
    "api": [("A JSON API should return:", [("Consistent fields and status codes", True), ("HTML for every error", False), ("Secret settings", False)]), ("Session writes normally need:", [("Authentication and CSRF", True), ("Only colour validation", False), ("No validation", False)]), ("Fetch failure should show:", [("A recoverable error state", True), ("A blank page", False), ("A stack trace to users", False)])],
    "testing": [("A regression test protects:", [("Previously fixed behaviour", True), ("Only visual colours", False), ("Passwords", False)]), ("Tests should assert:", [("Response and database state", True), ("Only that code ran", False), ("Production data", False)]), ("Security findings should become:", [("Fixes plus regression tests", True), ("Hidden comments", False), ("Ignored warnings", False)])],
    "automation": [("CI should run on:", [("Pushes and pull requests", True), ("Only a developer laptop", False), ("User login", False)]), ("Migration drift check detects:", [("Model changes without migrations", True), ("CSS contrast", False), ("README spelling", False)]), ("Secrets belong in:", [("Protected environment settings", True), ("Git history", False), ("Screenshots", False)])],
    "deploy": [("Production secrets should be:", [("Environment variables", True), ("Committed files", False), ("Public URLs", False)]), ("A smoke test checks:", [("Main deployed journeys", True), ("Only the logo", False), ("The local editor", False)]), ("A healthy deploy is confirmed by:", [("Working service and checks", True), ("Build start only", False), ("A commit message", False)])],
    "capstone": [("Acceptance criteria should be:", [("Measurable", True), ("Hidden", False), ("Unrelated to features", False)]), ("A release should use:", [("The exact reviewed commit", True), ("Uncommitted files", False), ("A different demo", False)]), ("Handover must include:", [("Setup, tests, limits and demo", True), ("Passwords", False), ("Only screenshots", False)])],
    "files": [("Imports should be saved:", [("After preview and validation", True), ("Before parsing", False), ("Without limits", False)]), ("Exports must include:", [("Only the signed-in user's approved fields", True), ("All users", False), ("Passwords", False)]), ("Spreadsheet formulas require:", [("Safe escaping", True), ("eval", False), ("No review", False)])],
    "dbadvanced": [("Aggregation should be scoped:", [("Before calculating counts", True), ("After exposing data", False), ("Never", False)]), ("Query optimization starts with:", [("Measurement", True), ("Random indexes", False), ("Removing tests", False)]), ("A constraint needs:", [("Migration-compatible existing data", True), ("Only CSS", False), ("No tests", False)])],
    "uxadvanced": [("Progressive enhancement keeps:", [("A working normal form fallback", True), ("JavaScript as the only path", False), ("No error state", False)]), ("Accessibility testing includes:", [("Keyboard and focus", True), ("Only mouse hover", False), ("Only desktop", False)]), ("Performance work should compare:", [("Before and after measurements", True), ("Opinions only", False), ("Passwords", False)])],
    "operations": [("A health endpoint should be:", [("Fast and side-effect free", True), ("A full data export", False), ("A secret dump", False)]), ("A backup is trusted after:", [("A tested restore", True), ("File creation only", False), ("A screenshot", False)]), ("Safe logs should exclude:", [("Secrets and full personal data", True), ("Event names", False), ("Severity", False)])],
}


def project_options():
    return [(key, item["title"]) for key, item in PROJECT_CHOICES.items()]


def readiness_score(post_data):
    return sum(post_data.get(item["id"]) == item["answer"] for item in READINESS_QUESTIONS)


def knowledge_check_for(week_key):
    bank = CHECK_BANK.get(week_key, [
        ("API keys should be stored in:", [("Environment variables", True), ("Public source code", False), ("The browser URL", False)]),
        ("AI output should be:", [("Validated and tested", True), ("Trusted automatically", False), ("Executed directly", False)]),
        ("When evidence is missing, the app should:", [("Say it cannot answer reliably", True), ("Invent an answer", False), ("Hide the error", False)]),
    ])
    rows = []
    for index, (question, options) in enumerate(bank, 1):
        rows.append({
            "id": f"k{index}",
            "question": question,
            "options": [{"value": chr(97 + option_index), "text": text, "correct": correct}
                        for option_index, (text, correct) in enumerate(options)],
        })
    return rows


def knowledge_answers(week_key):
    return {
        row["id"]: next(option["value"] for option in row["options"] if option["correct"])
        for row in knowledge_check_for(week_key)
    }


def lesson_support(week_key, day_number, assignment, methods):
    method_steps = [step.strip() for step in methods[day_number - 1].split("|")]
    example, practice = MICRO_LEARNING.get(week_key, (
        "A small AI feature with validated input, a controlled prompt and a checked response.",
        "Build the smallest working version with fake data before connecting the complete project.",
    ))
    return {
        "worked_example": example,
        "practice": practice,
        "hints": [
            f"Review the weekly concepts and identify the smallest output required by: {assignment}",
            method_steps[0],
            "Start with the smallest working version, verify it, and then add the remaining validation and edge cases.",
        ],
        "errors": COMMON_ERRORS.get(week_key, [
            ("The model response is inconsistent", "Strengthen the prompt, require structured output and test several representative inputs."),
            ("The API request fails", "Check the environment variable, provider status, model name, limits and the returned error without exposing the key."),
            ("The answer is unsupported", "Ground the answer in supplied evidence and return an honest no-answer state when evidence is missing."),
        ]),
    }


def starter_files(choice, choices=None):
    choices = choices or PROJECT_CHOICES
    project = choices[choice]
    model = project["model"]
    fields = project["fields"]
    field_lines = "\n".join(f"    {field} = None" for field in fields)
    is_ai = choice in GENAI_PROJECT_CHOICES
    readme = f"""# {project['title']}

Beginner starter kit for the Kaizen Arohana {'Generative AI Application Development' if is_ai else 'Python Full Stack'} internship.

## First task
1. Create and activate a virtual environment.
2. Install the dependencies.
3. Replace the placeholder fields in starter.py with sample values.
4. Run the script and commit your result.

The starter kit gives structure, not the final project solution.
"""
    starter = f'''"""Week 0 starter — replace placeholders with your own implementation."""


class {model}:
    def __init__(self):
{field_lines}

    def validate(self):
        """Return a list of validation messages."""
        return []


if __name__ == "__main__":
    item = {model}()
    print(item.__dict__)
'''
    return {
        "README.md": readme,
        ".gitignore": ".venv/\n__pycache__/\n.env\n*.sqlite3\n",
        "requirements.txt": "Django>=5.2,<7\npython-dotenv>=1.0\n" + ("google-genai>=1.0\n" if is_ai else ""),
        "starter.py": starter,
    }
