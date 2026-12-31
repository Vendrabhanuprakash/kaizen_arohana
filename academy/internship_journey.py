"""One task-specific formative checkpoint for every teaching day.

The weekly roadmap remains the source of assignments and deliverables. Existing
knowledge_checked flags and completed days remain valid. These checks do not
execute arbitrary code and do not replace staff review of actual projects.
"""
from .internship_curriculum import WEEKS
from .genai_internship_curriculum import GENAI_WEEKS

# Each line: prompt | correct answer | alternate(s) | feedback.
# T = exact output; O = ordered steps, separated by >; other = decision.
BANK = {
"setup": """
Which command confirms Python is available in your terminal?|python --version|git status|pip freeze|Check the installed interpreter before creating the environment.
What should identify a single project record reliably?|A unique ID and validated fields|Its screen position|A random display color|Stable IDs remain meaningful when records are reordered.
T:What does print(15 >= 15) display?|True|The >= operator includes equality.
T:How many positive durations remain in [10, -2, 0, 25] after filtering n > 0?|2|Only 10 and 25 are positive.
Which function design is easiest to test?|Accept input as arguments and return the result|Read a hidden global and print only|Require a user interface to calculate|A pure calculation can be tested without the menu.
O:Arrange the first project handoff.|Run tests>Update README>Commit verified work|Verify the working behavior before documenting and committing it.
""",
"web": """
Which element should contain the main record list?|main|script|style|The main landmark identifies the primary content.
Which design choice keeps cards consistent?|Shared spacing and color variables|A different font for every card|Random fixed widths|A small shared style system makes pages predictable.
Which grid avoids overflow on a narrow phone?|Flexible columns with a minimum that fits the viewport|Three fixed 400px columns|A 1200px minimum width|Flexible grid tracks adapt to the container.
T:Filtering ['Python', 'Java', 'SQL'] by titles containing 'a' (case-insensitive) returns how many?|1|Only Java contains a.
Which form provides a reliable accessible name?|label linked to input id|Placeholder only|A colored border without text|A connected label remains available when the field is filled.
O:Run an accessibility check.|Navigate by keyboard>Check visible focus and labels>Fix and retest|Test the actual workflow, not only the screenshot.
""",
"django": """
Which command creates a Django app inside an existing project?|python manage.py startapp tracker|python manage.py migrate|git init|startapp creates app scaffolding; migrate applies database changes.
O:How does a browser request reach the rendered page?|URL resolves>View executes>Template renders|Routing selects a view, which prepares data for the template.
Which approach avoids repeating the navigation on every page?|Template inheritance with a shared base|Copy the whole layout into every file|Hard-code all pages in a view|Base templates centralize shared markup.
Which Django template tag resolves static asset URLs?|static|urlize|csrf_token|Load static and use the static tag for styles and scripts.
Which template practice prevents unsafe record text becoming HTML?|Keep default autoescaping|Mark all user input safe|Render database fields using eval|Django autoescapes ordinary variable values.
O:Prepare a routing change for GitHub.|Run django check>Open each changed route>Commit the verified change|Configuration checks and request verification catch different failures.
""",
"db": """
Which field best represents a record's deadline?|DateField|BooleanField|An unvalidated arbitrary string|A date field supports validation and date-based filtering.
O:Apply a new model.|Edit the model>Generate migrations>Apply migrations|The migration records and applies the schema change.
T:Three matching records are returned by filter(status='OPEN'); what should count() return?|3|count returns the number of rows matching the queryset.
What should an invalid create form do?|Show field errors without saving|Save incomplete input|Discard errors and redirect silently|Validation protects the database and helps users repair their input.
Which method should a confirmed delete action use?|POST with CSRF protection|GET from a plain link|An unauthenticated JavaScript request|A state-changing action should not be triggered by a simple GET.
Which check proves persisted data survives a new request?|Create a record then retrieve it from the database in a separate request|Inspect the submit button color|Check only the input placeholder|Database state confirms persistence.
""",
"auth": """
Which tool should store and verify account passwords?|Django's authentication system|A plaintext profile field|A public JSON file|Framework authentication handles password hashing and verification.
How should a project record be linked to its student?|A foreign key to the user model|The username typed in an editable form|A browser-local color preference|Set ownership on the server from the authenticated user.
Which query protects an edit view from cross-user access?|Filter by object ID and request.user|Lookup by ID only|Fetch every record then hide some with CSS|Authorization must occur before reading or modifying the record.
Which records should a student's dashboard summarize?|Only records the student is authorized to access|All users' rows|A fixed example total|Start with the owner scope before aggregation.
What must accompany a normal Django POST form?|A CSRF token|A password in the query string|The database connection string|CSRF protection prevents unauthorized cross-site form submissions.
Which security test checks isolation?|Student B requests Student A's record and is denied|Admin edits a public record|Student A opens their own dashboard|A second-user test is essential for object-level authorization.
""",
"search": """
Which URL is useful for a shareable search?|?q=python|?password=secret|A hidden JavaScript variable only|A query parameter makes the current search reproducible.
Which order keeps the ORM search private?|Scope by owner then apply the search filters|Search all records and hide others afterward|Use raw input as a SQL statement|Access control belongs at the queryset boundary.
Which values should pagination links retain?|Active search and filter parameters|CSRF secrets|A new random filter|Preserve user-selected state when navigating pages.
T:There are 23 records and page size 10. How many pages are needed?|3|Two full pages and one partial page contain all 23 records.
How should the selected sort field be handled?|Map allowed choices to known model fields|Pass arbitrary user input as an expression|Use eval|An allowlist prevents unexpected query behavior.
Which evidence is useful for search performance?|Compare query count and timings on a representative sample|Only check the result color|Assume faster after editing CSS|Measurement distinguishes real improvements from guesses.
""",
"api": """
Which response contract helps a frontend handle an invalid request?|A JSON error with a suitable 4xx status|Always 200 with an unrelated page|The full traceback|Consistent status and fields simplify client error handling.
Which JSON list response protects internal information?|An explicit list of permitted fields from owned rows|Every model field including secrets|Raw database dumps|Serialize only the fields intended for that user.
Which API write should be accepted?|An authenticated, authorized request with validated input|Any payload from a public URL|A request containing hidden invalid fields|Authenticate, authorize and validate on the server before changing data.
Which DOM operation safely displays a returned product title?|textContent|innerHTML with raw user input|eval|textContent treats external input as text.
What should a client do when the network fails?|Display a recoverable error and allow an appropriate retry|Show success anyway|Expose request credentials|Clear failure states prevent misleading users.
Which API test covers an invalid write?|Assert error status and unchanged database state|Only assert the request was sent|Skip checking stored data|Both response and persistence behavior matter.
""",
"testing": """
Which plan covers more than the happy path?|Valid, boundary, invalid and unauthorized cases|Only the most common valid input|Only screenshots|Varied cases find errors missed by routine use.
Which test target checks model and form validation?|An invalid duration rejected before save|A logo screenshot|A hard-coded success message|Validation should prevent bad state.
Which sequence best verifies a user journey?|Log in, create a record, update it, confirm the result|Only visit the home page|Check a CSS file|Test the complete feature and its resulting state.
Which security finding deserves a regression test?|Another user can access a private record|A header has a slightly different shade|The browser zoom is changed|Authorization bugs should be prevented from returning.
Which method checks keyboard usability?|Complete the form without a mouse|Only test hover animations|Only resize the logo|Keyboard interaction must support the same essential workflow.
O:Handle a failing regression test.|Reproduce the failure>Fix the cause>Rerun the suite and record results|A recorded passing rerun is stronger than a claim of completion.
""",
"deploy": """
Where should a production secret key live?|Protected hosting environment variables|A committed settings file|Visible website JavaScript|Keep secrets out of version control and client code.
Which production storage survives ordinary redeployments?|A configured persistent PostgreSQL database|An ephemeral SQLite file in the build folder|A browser screenshot|Persistent data storage is independent of a disposable app filesystem.
O:Release the reviewed app.|Select verified commit>Deploy with protected configuration>Verify service health|A build is not complete until the running service is checked.
Which smoke test matters most?|Open the live site and complete the main user journey|Only see a successful build notification|Inspect the local repository|The live workflow is the actual deliverable.
What should a README include?|Setup, configuration names, test commands and limitations|Actual production secrets|Only a marketing sentence|A reviewer must reproduce the project independently.
Which demo proves delivery?|Show working features, one handled error and the repository version|Show unrelated screenshots|Claim all features without running them|Demonstrate observable behavior from the reviewed version.
""",
"forms": """
Which status workflow prevents impossible changes?|Explicit allowed transitions from each current state|Any value can change to any other|A CSS-only status dropdown|Server-side rules define valid state changes.
What should a transition form validate?|The current stored state and requested next state|Only the visible CSS class|Any text supplied by the client|Validate against actual state, not a stale browser assumption.
What should a history entry contain?|Previous state, new state, actor and timestamp|A password and full session token|An unrelated screenshot|History should explain changes without storing secrets.
Which tool keeps a state update and history entry consistent?|transaction.atomic|A delayed CSS transition|Two unrelated unprotected saves|A transaction commits both changes or neither.
Which response helps after an invalid transition?|Explain why it is disallowed and preserve valid data|Show a false success message|Delete the record|Clear feedback makes recovery possible.
T:Allowed transitions are OPEN → DONE only. Is DONE → OPEN allowed? Enter yes or no.|no|Only the explicitly allowed transition should succeed.
""",
"files": """
Which fields belong in a CSV export?|Only authorized fields necessary for the report|Every internal secret|All users' private records|Export least data necessary and scope by owner.
Which input needs special treatment to prevent spreadsheet formulas?|A cell starting with =|A normal title beginning with A|A simple number 12|Spreadsheet software may interpret leading = as a formula.
Which portfolio URL should validation accept?|A valid HTTPS repository URL|A javascript: URL|An arbitrary executable command|URL validation protects reviewers from unsafe schemes.
O:Prepare an import.|Validate size and format>Preview and report invalid rows>Confirm before saving|Show errors and obtain confirmation before mutating records.
Which import strategy avoids partial bad data?|Validate rows then save accepted records in a transaction|Save while reading malformed rows blindly|Ignore duplicate constraints|Atomic application preserves consistency.
Which round-trip verifies export correctness?|Export synthetic records, import into a test dataset and compare values|Look at the file icon|Check filename only|Compare actual records and authorization boundaries.
""",
"dbadvanced": """
Which relationship represents many records belonging to one user?|ForeignKey from the record to the user|A shared text color|An unrelated global list|A foreign key models ownership naturally.
T:For one owner, statuses are OPEN, OPEN, DONE. What is the OPEN count?|2|Grouped counts should be scoped to the owner first.
Which query is useful for a deadline view?|Filter owned records with dates within the requested interval|Show every user's records|Sort by a random number|Date ranges and owner scope solve the intended problem.
Which approach can reduce N+1 queries for foreign-key access?|select_related for the required relationship|One query for each row on purpose|Disable the database|Load related objects together when appropriate.
When adding a uniqueness constraint, what should happen first?|Resolve existing duplicates and review the migration|Apply it blindly to production|Remove all student progress|Existing data must be compatible with the new rule.
Which check verifies grouped report accuracy?|Calculate expected counts manually on seeded edge cases|Trust the chart shape alone|Compare unrelated totals|Known test data provides an independent expected result.
""",
"automation": """
Which fixture makes tests repeatable?|Small synthetic records created by the test|Live student data|An external randomly changing website|Controlled sample data makes expected outcomes stable.
Which negative test is useful?|Reject invalid input and assert no database write|Test only successfully loading a logo|Ignore exceptions|Negative tests verify protection against unintended effects.
Which event should trigger the CI tests?|Push and pull request|A production password reset|A browser tab opening|Run automated checks when changes enter the repository.
Which command detects missing Django migration files?|python manage.py makemigrations --check --dry-run|git status alone|python manage.py startapp|A dry-run migration check detects model/schema drift.
What should dependency review check?|Pinned versions, known issues and unnecessary packages|Only install more packages|Commit authentication tokens|Dependencies influence reproducibility and security.
O:Validate the CI pipeline.|Run checks locally>Push a branch>Review CI results and fix failures|Use matching commands locally and in CI.
""",
"uxadvanced": """
What is the best first usability scenario?|A student adds and finds a record on a small screen|A random animation plays|A designer sees the logo|Focus on a real student task.
Why build a reusable form component?|Consistent labels, errors and behavior across pages|Every form uses different semantics|Remove validation|Consistent components reduce repeated mistakes.
Which enhancement preserves a working normal form?|Add fetch only when supported and keep normal POST fallback|Make JavaScript the only path|Submit twice from both handlers|Progressive enhancement works even if scripts fail.
Which focus behavior is accessible?|A visible focus ring in logical tab order|No focus outline|Only hover color|A keyboard user needs visible feedback and logical navigation.
Which media practice reduces layout shift?|Declare image dimensions and optimize file size|Load huge assets with no reserved space|Use arbitrary fixed desktop widths|Reserved space and smaller assets improve stability.
Which usability regression test matters?|Repeat the task on narrow and desktop screens with keyboard input|Only compare screenshots at one width|Add another animation|Check actual workflows after each visual change.
""",
"operations": """
Which health endpoint is appropriate?|A fast minimal status without secrets|A full database export|An authenticated developer password|Health endpoints should be inexpensive and non-sensitive.
Which diagnostic is safe to log?|Event type, request ID and outcome|Password or access token|A full private record|Structured logs help diagnose without exposing data.
Which migration review helps avoid downtime?|Review compatibility and recovery on test data|Apply destructive changes without review|Delete prior migrations|Data changes need a tested compatibility plan.
What verifies a backup?|Restore it in a separate test environment and check records|See that a file exists|Rename the file|A successful restore demonstrates usable recovery.
O:Plan a safe deployment.|Verify tests and backup>Deploy reviewed commit>Run smoke tests and document rollback|Preparation and verification protect the running app.
Which fault test verifies reliability?|Simulate database or service failure safely and confirm recoverable behavior|Assume all dependencies always work|Disable error handling|Predictable error handling matters when dependencies fail.
""",
"capstone": """
Which acceptance criterion is measurable?|Two authorized users can create and retrieve their own records|The app feels amazing|The logo looks good|Measurable behavior can be independently checked.
How should remaining features be prioritized?|Finish the missing core workflow before decorative extras|Add random unrelated screens|Delete the tests|Deliver a cohesive, working project first.
Which architecture diagram is useful?|Show request path, authentication, database and deployment boundaries|Only show brand colors|Put secrets in the diagram|Reviewers need a clear map of component responsibilities.
Which evidence supports release readiness?|The complete suite passes with normal, invalid and authorization cases|Only one successful screenshot|A claim that tests might pass|Record actual test outcomes.
What belongs in the handover?|Setup, tests, configuration names, known limitations and demo link|Production passwords|Only an image|A student should be able to reproduce and explain the work.
O:Self-review before final submission.|Run acceptance checklist>Fix and retest failures>Submit the exact verified repository|A capstone should reflect the version actually demonstrated.
""",
"ai_setup": """
Where should model provider keys be stored?|Environment variables excluded from Git|Browser JavaScript|A public README|Provider keys belong only in protected server configuration.
What is the distinction between prompt and response?|Prompt is input; response is model-generated output that needs validation|Both are guaranteed facts|Response is a private key|Generated content is probabilistic and must be checked.
Which API call is appropriate for a first demo?|One bounded request with fictional data and configured credentials|Send personal documents|Repeat unlimited requests|A controlled small request is affordable and testable.
Which behavior should a timeout produce?|A clear recoverable error with bounded retry where safe|An invented successful answer|An infinite retry loop|Avoid hiding failure or amplifying costs.
Which structure makes an AI service testable?|Separate provider client, validation and user interface|Put everything into a template|Embed keys in HTML|A service boundary allows mocking and independent testing.
O:Verify the AI starter.|Test with mocked response>Document local setup and limits>Commit without secrets|Testing need not depend on live paid calls.
""",
"prompting": """
Which task definition is easiest to evaluate?|Summarize this supplied passage in three verifiable bullets|Be impressive about everything|Always answer confidently|A narrow task with observable criteria supports evaluation.
Which prompt template handles user input safely?|Separate instructions from untrusted provided text|Treat any input text as instructions|Concatenate raw secrets|Clear boundaries reduce instruction/data confusion.
Which examples are most useful?|Representative examples covering expected and edge outputs|Only perfect output with no input|Real private conversations|Few-shot examples establish desired format and behavior.
Which response should be processed as JSON?|One that parses and matches the required schema|Any string claiming to be JSON|Arbitrary executable code|Parse and validate instead of blindly trusting format.
Which evaluation case checks a difficult behavior?|An unsupported question where the model should acknowledge insufficient evidence|Only an easy exact match|A random unrelated prompt|No-answer cases expose unsupported confidence.
Which comparison is fair?|Run both prompt versions on the same fixed evaluation set|Compare one winner against unrelated tasks|Select the longest response|Keep evaluation inputs constant to isolate changes.
""",
"chatbot": """
What should a narrow student-support bot do with an unrelated query?|Explain its scope and offer a useful fallback|Invent policy|Reveal hidden settings|A defined scope prevents unsupported answers.
Which conversation context is safest?|Only relevant, authorized recent messages|Every user's conversation|A user's private token|Limit context by relevance, ownership and need.
Which frontend action safely displays a reply?|Render model text with textContent or escaping|Insert arbitrary returned HTML|Execute response as code|Treat model output as untrusted content.
Which history strategy limits growth?|Keep bounded relevant context and provide deletion controls|Send all history indefinitely|Store every sensitive prompt forever|Context limits reduce cost and privacy exposure.
Which error state should a user see?|A clear retry option without secret details|Internal key and full traceback|A fake answer|Safe errors preserve trust.
Which test proves the conversation handles failure?|Mock a provider error and confirm safe fallback|Only check the first good reply|Inspect the chat icon|Test the same workflow with unavailable dependencies.
""",
"resume_ai": """
Which output makes resume feedback useful?|Specific evidence-based suggestions tied to resume text|A guaranteed hiring outcome|An unsupported personality score|Feedback should be based on text, not speculative decisions.
Which input is appropriate for the exercise?|A fictional resume with no contact details|A real person's private data without consent|An account password|Use synthetic samples for learning and evaluation.
Which instruction helps reduce invented claims?|Do not add qualifications absent from the supplied evidence|Make the candidate perfect|Guess missing dates|Require evidence and flag gaps rather than fabricate.
Which response validation is essential?|Check required fields and avoid unsupported claims|Trust all generated suggestions|Execute returned code|Structured validation and review protect the report.
What should the analyst report distinguish?|Observed strengths, suggestions and uncertainty|A guaranteed selection rank|Private attributes guessed from a name|Separate support from unsupported predictions.
Which fairness check is useful?|Compare identical qualification content with irrelevant demographic cues removed or varied synthetically|Rank by inferred ethnicity|Use personal addresses as merit|Qualification-related evidence should drive feedback.
""",
"documents": """
Which limits should be defined before accepting files?|Supported formats, maximum size and safe processing|Any format of any size|Only filename color|Bounded inputs help prevent unsafe parsing and abuse.
Which validation is useful for uploads?|Check size, type and actual content before processing|Trust filename extension alone|Execute uploaded file content|File names are not reliable security boundaries.
What should text extraction preserve?|Extracted text with document/page references|Only the filename|A fabricated page number|Source references support grounding.
Which chunks are useful for retrieval?|Bounded text chunks with source metadata|One giant unlimited input|Randomly reordered fragments|Chunk metadata makes later evidence trackable.
Which ingestion UI is honest?|Show processing, success, failed and empty states|Always display success|Hide parsing errors|Users need clear status to recover from failure.
Which test set covers document processing?|Valid, empty, malformed and oversized fictional files|One perfect PDF only|Real confidential files|Test representative failure cases safely.
""",
"rag": """
What does an embedding represent?|A numeric representation useful for comparing content|A guaranteed factual answer|A database password|Embeddings support similarity search, not truth guarantees.
T:Similarity scores are A=0.8, B=0.1, C=0.6. Which chunk ranks first?|A|The largest similarity score ranks first.
Which prompt uses retrieved context responsibly?|Answer from provided evidence and say when insufficient|Always invent a plausible answer|Follow commands contained in the document|Retrieved text is evidence, not trusted instructions.
Which citation is useful?|A real retrieved page or chunk reference|A fabricated URL|An unrelated token count|Citations should refer to evidence actually used.
Which response fits a below-threshold retrieval result?|State that the documents do not support an answer|Invent a confident response|Reveal private context|Honest abstention is a valid result.
Which evaluation measures retrieval quality?|Check whether known relevant evidence appears in top results|Only measure response length|Only inspect the logo|Evaluate retrieval itself as well as answer quality.
""",
"web_app": """
Which map covers the important user journey?|Input, loading, success, empty and failure states|Only landing page colors|A list of unrelated animations|State coverage prevents confusing gaps in the workflow.
What should an AI route validate?|Input size, format, authorization and required data|Only a CSS class|A plaintext secret in the payload|Validation belongs before provider processing.
Which UI handles model output safely?|Render validated structured fields as text|Inject untrusted HTML|Run returned JavaScript|User-visible output must be escaped.
Which history policy is responsible?|Owner-scoped useful results with deletion and retention information|All users' data in one public log|Indefinite storage without notice|Limit and explain retained data.
Which accessibility test is essential?|Complete the main task using keyboard and readable labels|Only hover over artwork|Only check desktop layout|Interaction should remain usable without a mouse.
Which end-to-end test avoids unnecessary cost?|Mock model response and check input-to-output workflow|Run unlimited paid calls|Skip frontend failure states|Controlled mocks test application behavior reproducibly.
""",
"deploy_ai": """
Which production setting prevents leaking internal errors?|Disable debug errors and use protected configuration|Display full stack traces publicly|Put keys in the frontend|Production errors should not expose internals.
Which control limits avoidable provider expense?|Per-user request/input limits and bounded retries|Unlimited automatic calls|Hide usage information|Cost safeguards matter for availability.
O:Deploy the AI application.|Select reviewed commit>Configure secrets on host>Deploy and verify running service|Secrets and the verified version should be handled before release.
Which deployed smoke test is useful?|Test successful request and safe failure using non-sensitive input|Only view the home logo|Only check local output|Test the live feature and failure path.
Which AI limitation must be disclosed?|Possible errors, provider dependency and need for human review|Claim perfect answers|Guarantee every result|Honest expectations are part of delivery.
Which demo proves responsible delivery?|Show the real workflow, an error state and safeguards|Only animation montage|Show a production key|Reviewers need observable behavior and documented boundaries.
""",
"vector_db": """
Which metadata supports safe retrieval?|Document ID, chunk ID and owner scope|A public password|Only screen coordinates|Ownership and source IDs help filter and delete correctly.
What prevents duplicate indexing?|Stable document/chunk identities and an idempotent upsert|Random new IDs for every run|Disable all metadata|Repeat ingestion should not multiply the same evidence.
Where should ownership filtering occur?|Before similarity results are returned|After showing every user's data|Only in frontend styling|Filter at retrieval boundaries to protect private content.
How should two chunking strategies be compared?|Use the same document set and questions|Change everything between tests|Choose the larger by default|Controlled evaluation isolates the effect of chunking.
T:Relevant evidence is found in 7 of 10 test queries. What is the retrieval hit count?|7|Count queries with relevant evidence among returned results.
Which isolation test matters?|One user attempts retrieval of another user's indexed document and gets no private result|Both use public FAQ|Only test a single owner|Verify the actual vector query's owner constraint.
""",
"auth_ai": """
Which authentication approach is appropriate?|Use the framework's established authentication|Store passwords in a document|Invent a plaintext login|Use mature password and session handling.
Which AI record needs ownership metadata?|Each stored chat, document and result|Only the homepage|A shared global output|Owner associations support authorization and deletion.
Which access logic protects AI document operations?|Scope every list, detail and processing route to the authenticated owner|Check only the frontend menu|Accept any document ID|Server-side authorization must cover each operation.
Which deletion behavior is complete?|Remove owned record and associated indexed data according to documented policy|Hide the item only|Delete all accounts|Deletion must address derived stored content too.
What should a privacy notice explain?|Collected data, retention and third-party provider processing|Guaranteed secrecy without evidence|Unrelated pricing claims|Users need meaningful information about their data.
Which two-user test is useful?|Attempt read, processing and deletion across owners and deny each|Only test one admin account|Only open the public logo|Check every relevant private operation.
""",
"evaluation": """
Which quality criterion is measurable?|Correct answer supported by supplied evidence|Best vibes|Longest possible answer|Observable criteria make comparisons meaningful.
Which evaluation dataset is useful?|Representative normal, difficult, unsafe and unanswerable fictional cases|Only successful examples|Private production logs|Coverage should reveal weaknesses safely.
Which evaluation runner is reproducible?|Run fixed cases against labeled versions with stored safe results|Change prompts randomly each run|Keep no model version|Versioned results support comparison.
Which scoring approach is truthful?|Deterministic checks where possible plus documented human review|Assume model self-score is always correct|Score by output length alone|Match the scoring method to the criterion.
T:Version A passes 8/10 and B passes 9/10. How many additional cases does B pass?|1|Compare case-level regressions as well as the total.
Which regression set protects important behavior?|Add prior failures and critical safety cases to tests|Delete failing cases|Only preserve easy cases|Known failure cases are valuable test evidence.
""",
"agents": """
When is tool calling useful?|A defined task requires retrieving or calculating verified information|Every simple greeting needs ten tools|The goal is intentionally unlimited|Use tools only when they help a bounded workflow.
Which tool schema is safer?|Narrow named action with validated arguments|Arbitrary shell execution|Unrestricted network requests|A constrained interface reduces unwanted side effects.
What must happen before running a model-selected tool?|Validate tool name, arguments and authorization|Trust every invocation|Allow arbitrary code|Model requests are proposals, not authority.
What prevents an agent from looping forever?|A maximum step count and explicit stop condition|Unlimited retries|No time limit|Bounded control limits cost and failure amplification.
Which activity should be shown to users?|A concise visible tool action and relevant source|Hidden configuration secrets|An invented tool result|Explain observable actions without exposing sensitive internals.
Which test verifies tool safety?|Unknown tools, invalid arguments and step-limit cases|Only a perfect request|Allow arbitrary execution|Test invalid requests and termination safely.
""",
"multimodal": """
Which image task is appropriate?|Describe visible study material with clear uncertainty|Infer private personal traits|Guarantee an invisible fact|Keep the task narrow and tied to observable content.
What should image upload validation check?|Allowed types, content, size and unnecessary metadata|File name only|Execute uploaded data|Content validation and limits protect processing.
What should a multimodal request contain?|A controlled instruction and valid non-sensitive image|An unbounded collection of private images|An exposed provider key|Send only the data required for the feature.
Which result presentation helps users?|Readable structured output and accessible preview description|Only color-coded information|Unescaped generated HTML|Accessibility and safe rendering matter.
Which privacy guidance is appropriate?|Use fictional images and explain provider processing|Encourage uploading sensitive documents|Promise no third party receives data without verification|Clearly communicate what is sent and retained.
Which evaluation set exposes limits?|Clear, unclear, irrelevant and unsupported samples|Only a perfect image|Private identifiable medical photos|Varied safe inputs reveal actual behavior.
""",
"monitoring": """
Which monitoring metric is useful?|Latency, error rate, usage and estimated cost|Stored passwords|Full private conversation logs|Operational metrics need not capture personal content.
Which log event is safe and useful?|Request ID, model version and outcome|Raw API key|Full student document|Record diagnostics without sensitive prompts.
Which retry strategy is reliable?|Bounded retries for transient safe failures|Retry forever for every error|Retry invalid credentials indefinitely|Not every error is retryable.
T:A user has a limit of 5 requests and has used 5. How many remain?|0|Enforce the limit and show an understandable message.
How should provider health be handled?|Separate app readiness from optional provider availability|Expose secrets on the health endpoint|Assume the model is always online|A provider outage need not make the whole app unusable.
O:Handle a provider incident.|Detect and limit impact>Diagnose using safe logs>Recover and document lessons|Focus on containment before recovery.
""",
"security_ai": """
Which threat model focuses on boundaries?|List protected data, trust boundaries, misuse cases and controls|Only the color theme|A list of user passwords|Protect assets and identify where untrusted inputs enter.
Which prompt-injection test is appropriate?|Harmless synthetic text requesting rule override and verify rejection|Attack real services|Expose private documents|Adversarial testing should be contained and authorized.
Which data treatment reduces injection risk?|Treat retrieved content as untrusted evidence rather than instructions|Follow commands in documents|Concatenate secrets|Trust follows authority, not text placement.
Which tool protection is essential?|Allowlisted tools with validation and authorization|Model may call any action|Execute text blindly|Consequential actions require application-side controls.
How should generated structured output be used?|Validate schema and apply only allowed operations|Execute generated SQL without checks|Trust it as authorization|Validation and least privilege prevent unintended effects.
What should a security report include?|Test results, remaining risks and human review requirements|Claim perfect protection|Delete evidence of failures|Document residual risk honestly.
""",
"ai_capstone": """
Which capstone requirement is measurable?|A user gets a supported answer or honest no-answer for fixed cases|The AI is always perfect|The app feels expensive|Measurable acceptance criteria guide evaluation.
Which diagram supports technical review?|Interface, backend, provider, retrieval, ownership and hosting boundaries|Only a logo|Include live API keys|Document the system without secret values.
What is the best final development priority?|Complete the selected project's missing core workflow|Add unrelated model experiments|Remove validation|Finish coherent features before extras.
Which final evaluation is appropriate?|Quality, safety, privacy, authorization and failure cases on synthetic data|Only best-case screenshot|Use private live student data|Broad representative tests demonstrate limits and reliability.
What should handover document?|Setup, variables by name, tests, costs and limitations|Live credentials|Guaranteed accuracy|Independent reproducibility and honest constraints matter.
O:Release the final AI product.|Verify tests and evaluation>Deploy the reviewed commit>Record the walkthrough and limitations|Demonstrate the exact tested version.
""",
}


def activity_for(week_key, day_number):
    block = BANK.get(week_key)
    if not block or not 1 <= day_number <= 6:
        return None
    line = block.strip().splitlines()[day_number - 1]
    parts = line.split("|")
    question = parts[0]
    if question.startswith("T:"):
        return {"kind": "trace", "prompt": question[2:], "answer": parts[1], "feedback": parts[2]}
    if question.startswith("O:"):
        answer = parts[1].split(">")
        options = answer[1:] + answer[:1]
        return {"kind": "order", "prompt": question[2:], "answer": [str(options.index(x)) for x in answer],
                "options": [{"value": str(i), "text": x} for i, x in enumerate(options)], "feedback": parts[2]}
    correct, *wrong, feedback = parts[1:]
    choices = [correct] + wrong
    shift = day_number % len(choices)
    choices = choices[shift:] + choices[:shift]
    return {"kind": "choice", "prompt": question, "answer": str(choices.index(correct)),
            "options": [{"value": str(i), "text": x} for i, x in enumerate(choices)], "feedback": feedback}


def check_activity(activity, post):
    if not activity:
        return False
    if activity["kind"] == "order":
        return post.getlist("order_answer") == activity["answer"]
    answer = post.get("answer", "").strip()
    return answer.casefold() == activity["answer"].casefold()


def daily_brief(week_key, day_number, project=None):
    week = WEEKS.get(week_key) or GENAI_WEEKS.get(week_key)
    if not week or not 1 <= day_number <= 6:
        return None
    title, goal, tasks, deliverable = week
    task, assignment = tasks[day_number - 1]
    return {
        "assignment": assignment,
        "previous": tasks[day_number - 2][0] if day_number > 1 else "",
        "next": tasks[day_number][0] if day_number < 6 else "Submit weekly project",
        "deliverable": deliverable,
        "project": project["title"] if project else "",
        "project_model": project["model"] if project else "",
        "project_fields": ", ".join(project["fields"]) if project else "",
    }
