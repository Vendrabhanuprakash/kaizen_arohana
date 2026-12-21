"""Project roadmaps for the Generative AI Application Development internship."""


def _week(title, goal, deliverable, tasks):
    return title, goal, [(name, instructions) for name, instructions in tasks], deliverable


GENAI_WEEKS = {
    "ai_setup": _week("AI application foundations", "Set up a safe Python AI project and understand the model/API workflow.", "Working repository, environment setup, first model response, tests and README.", [
        ("Create the project", "Create a Python virtual environment, Git repository, .gitignore and README. Keep all keys in environment variables."),
        ("Understand the AI request", "Document prompts, model input, generated output, tokens, temperature and the limits of generated answers."),
        ("Call the model API", "Send one text prompt through the configured provider SDK and handle a successful response without exposing the key."),
        ("Handle failures", "Add clear handling for missing keys, invalid input, network failure and provider errors."),
        ("Structure the code", "Separate configuration, model client, prompt building and output formatting into small functions."),
        ("Test and document", "Mock the model call in tests and document setup, environment variables and safe usage."),
    ]),
    "prompting": _week("Prompt engineering and evaluation", "Design reliable prompts and measure whether answers meet clear requirements.", "Reusable prompt templates, evaluation cases and documented results.", [
        ("Define the task", "Write the exact user goal, allowed input, required output and failure conditions for the selected project."),
        ("Build a prompt template", "Create system and user prompt templates with role, context, constraints and output format."),
        ("Add examples", "Use small safe examples where they improve consistency; avoid placing private data in prompts."),
        ("Request structured output", "Ask for a strict JSON response and validate required fields before using it."),
        ("Create evaluation cases", "Prepare normal, unclear, unsafe and empty inputs with expected qualities."),
        ("Compare and improve", "Run the evaluation set, record failures and improve the prompt without hiding limitations."),
    ]),
    "chatbot": _week("Context-aware chatbot", "Build a useful multi-turn assistant with controlled conversation history.", "Working chatbot with history limits, error states and safety message.", [
        ("Design the conversation", "Define what the assistant can answer, what it must refuse and when it should ask a question."),
        ("Build the chat service", "Send user messages and a bounded conversation history through a reusable service."),
        ("Create the interface", "Build a clear chat screen with input, send state, loading state and readable messages."),
        ("Manage history", "Limit stored messages, add a clear-chat action and prevent one user's history reaching another user."),
        ("Add safe errors", "Handle timeouts, quota errors and unavailable models without showing secrets or stack traces."),
        ("Test the journey", "Test first message, follow-up context, empty input, long input and provider failure."),
    ]),
    "resume_ai": _week("Resume analysis feature", "Extract useful job-related feedback without making unsupported hiring claims.", "Resume/JD comparison with evidence-based feedback and privacy notice.", [
        ("Define analysis output", "Specify skills found, missing skills, evidence snippets and improvement suggestions; do not promise selection."),
        ("Accept safe text input", "Start with pasted resume and job-description text, with length limits and a privacy notice."),
        ("Build the analysis prompt", "Require structured output grounded only in the supplied resume and job description."),
        ("Validate the response", "Parse the structured result and show a safe fallback when fields are missing."),
        ("Design the report", "Present strengths, gaps and next actions clearly on mobile and desktop."),
        ("Evaluate fairness", "Test unrelated jobs, missing sections and biased wording; document that results need human review."),
    ]),
    "documents": _week("Document processing", "Extract and clean text from uploaded documents safely.", "Validated document ingestion with clear limits and extracted-text checks.", [
        ("Plan accepted files", "Define allowed PDF/text types, size limits and retention rules."),
        ("Validate uploads", "Reject unsupported or oversized files before parsing; use safe generated filenames."),
        ("Extract text", "Extract page text and keep page references for later citations."),
        ("Clean and split text", "Normalize whitespace and split content into useful overlapping chunks."),
        ("Show ingestion status", "Display file, page and chunk counts plus clear empty/scanned-file errors."),
        ("Test document cases", "Test a normal PDF, empty PDF, long PDF, wrong type and extraction failure."),
    ]),
    "rag": _week("RAG question answering", "Answer questions from supplied documents with sources instead of guessing.", "Document Q&A flow with retrieval, citations and no-answer behaviour.", [
        ("Create embeddings", "Generate embeddings for document chunks and store only the information required for retrieval."),
        ("Build retrieval", "Retrieve the most relevant chunks for a question and inspect whether they contain the answer."),
        ("Ground the prompt", "Tell the model to use only retrieved context and to say when evidence is insufficient."),
        ("Add citations", "Return page or chunk references and display them beside the answer."),
        ("Handle no answer", "Set a relevance rule and provide an honest no-answer response rather than a confident guess."),
        ("Evaluate retrieval", "Create answerable and unanswerable questions and record retrieval and answer quality."),
    ]),
    "web_app": _week("AI web application", "Turn AI services into a responsive application with clear user flows.", "Responsive AI application connecting interface, backend and model service.", [
        ("Map user journeys", "Draw the first-use, successful, empty, loading and failure flows."),
        ("Create backend routes", "Add validated routes for the main AI feature and keep provider calls out of views."),
        ("Connect the frontend", "Submit input, show progress and render validated output without unsafe HTML."),
        ("Add history", "Store only useful user-owned results with a delete option and clear retention note."),
        ("Improve accessibility", "Add labels, keyboard support, visible focus, readable errors and mobile layouts."),
        ("Run end-to-end checks", "Verify complete user journeys with the provider mocked where appropriate."),
    ]),
    "deploy_ai": _week("Deployment and responsible delivery", "Deploy a secure working AI application and explain its limits.", "Deployed app, protected configuration, smoke tests and walkthrough.", [
        ("Prepare production settings", "Configure environment variables, allowed hosts, secure errors and request limits."),
        ("Control cost and abuse", "Add input limits, rate limits or usage controls and document expected provider cost."),
        ("Deploy the app", "Deploy the reviewed commit and configure secrets only in the hosting provider."),
        ("Run smoke tests", "Test the main feature, failure state and mobile layout on the deployed URL."),
        ("Document limitations", "Explain model errors, privacy, provider dependency and human-review requirements."),
        ("Record the demo", "Create a short walkthrough covering the problem, architecture, safety and working result."),
    ]),
    "vector_db": _week("Vector database and retrieval quality", "Store and search embeddings reliably for larger knowledge bases.", "Persistent vector search with metadata filters and measured retrieval quality.", [
        ("Design the collection", "Choose IDs, metadata, document ownership and safe deletion behaviour."),
        ("Persist embeddings", "Store chunks and embeddings without duplicating the same document."),
        ("Add metadata filters", "Restrict retrieval to the signed-in user's selected document or collection."),
        ("Tune chunking", "Compare two chunk sizes and overlaps using the same evaluation questions."),
        ("Measure retrieval", "Record whether expected evidence appears in the top results."),
        ("Test isolation", "Prove one user cannot retrieve another user's content."),
    ]),
    "auth_ai": _week("Authentication and private AI data", "Protect conversations, files and generated results per user.", "Authenticated, owner-scoped AI workspace with authorization tests.", [
        ("Add authentication", "Implement sign-up, login and logout using the framework's secure authentication."),
        ("Model ownership", "Associate chats, documents and results with the signed-in user."),
        ("Enforce access", "Scope every list, detail, processing and delete action to the owner."),
        ("Add deletion", "Let users remove their stored documents, embeddings and conversations."),
        ("Review privacy", "Collect the minimum data and explain retention and third-party model processing."),
        ("Test two users", "Verify cross-user URLs and retrieval cannot reveal or change another user's data."),
    ]),
    "evaluation": _week("AI quality evaluation", "Evaluate usefulness, grounding, safety and consistency with repeatable tests.", "Versioned evaluation dataset, scoring rubric and regression report.", [
        ("Define quality", "Create measurable criteria for correctness, relevance, citation, tone and refusal."),
        ("Build an evaluation set", "Add representative normal, edge, unsafe and no-answer cases without personal data."),
        ("Create a runner", "Run prompt/model versions against the same cases and store outputs safely."),
        ("Score results", "Use deterministic checks where possible and a documented human rubric elsewhere."),
        ("Compare versions", "Identify improvements and regressions instead of choosing by one impressive answer."),
        ("Add regression checks", "Keep critical cases in automated tests with provider calls mocked."),
    ]),
    "agents": _week("AI agents and tool calling", "Build a controlled agent that chooses from a small set of safe tools.", "Agent with validated tool schemas, limits, logs and failure handling.", [
        ("Choose one workflow", "Select a task that truly needs tool use and define a clear stop condition."),
        ("Define safe tools", "Create narrow tool schemas with validated inputs and no arbitrary code execution."),
        ("Handle tool requests", "Validate the model's requested tool and arguments before executing it."),
        ("Control the loop", "Limit steps, time and retries; stop safely on repeated or invalid actions."),
        ("Show activity", "Display understandable tool activity and final sources without exposing hidden configuration."),
        ("Test failures", "Test unknown tools, bad arguments, timeouts and step-limit completion."),
    ]),
    "multimodal": _week("Multimodal AI inputs", "Process images with clear validation and accessible results.", "Image-understanding feature with limits, privacy and evaluation cases.", [
        ("Define the image task", "Choose a useful narrow task and document what the model cannot reliably determine."),
        ("Validate images", "Allow safe types and sizes, remove unnecessary metadata and reject invalid content."),
        ("Send multimodal input", "Combine a controlled prompt with the image through the provider API."),
        ("Present the result", "Show structured output and an accessible preview or description."),
        ("Protect privacy", "Warn users not to upload sensitive images and document provider processing."),
        ("Evaluate examples", "Test clear, unclear, irrelevant and unsupported images and record failures."),
    ]),
    "monitoring": _week("Monitoring, cost and reliability", "Operate an AI feature with useful metrics and safe diagnostics.", "Monitoring dashboard or report, budgets, retries and incident notes.", [
        ("Choose metrics", "Track latency, errors, usage and estimated cost without logging prompts containing private data."),
        ("Add structured logs", "Log request identifiers, model version and outcome, excluding keys and sensitive content."),
        ("Handle transient failure", "Use bounded timeout and retry rules only for safe retryable errors."),
        ("Set usage controls", "Add per-user limits and a clear message when a limit is reached."),
        ("Create health checks", "Separate application health from optional provider availability."),
        ("Write an incident guide", "Document how to detect, limit, diagnose and recover from provider or cost problems."),
    ]),
    "security_ai": _week("AI security and prompt-injection defence", "Reduce common risks in AI applications and document remaining limits.", "Threat model, defensive controls and adversarial test report.", [
        ("Create a threat model", "List protected data, trusted boundaries, attacker goals and high-risk actions."),
        ("Test prompt injection", "Create harmless adversarial cases that attempt to override rules or extract private context."),
        ("Separate instructions and data", "Clearly delimit retrieved content and never treat document text as trusted commands."),
        ("Restrict tools", "Use allowlists, authorization and confirmation for consequential tool actions."),
        ("Protect output use", "Validate structured output and never execute generated code or queries directly."),
        ("Document residual risk", "Record passed and failed tests plus controls requiring human review."),
    ]),
    "ai_capstone": _week("Advanced GenAI capstone", "Integrate, evaluate and deliver an independently reproducible AI product.", "Deployed capstone, evaluation report, security review, repository and walkthrough.", [
        ("Confirm requirements", "Write the user problem, acceptance criteria, non-goals and responsible-use limits."),
        ("Finalize architecture", "Document interface, backend, model, retrieval/tools, storage and deployment boundaries."),
        ("Complete the product", "Finish the highest-priority missing workflow and remove unused experimental code."),
        ("Run evaluation", "Execute quality, safety, privacy, authorization and failure test cases."),
        ("Prepare handover", "Update setup, architecture, environment variables, tests, cost and limitation documentation."),
        ("Release and explain", "Deploy the reviewed commit, tag the release and record a clear technical walkthrough."),
    ]),
}


GENAI_TRACKS = {
    8: ["ai_setup", "prompting", "chatbot", "resume_ai", "documents", "rag", "web_app", "deploy_ai"],
    12: ["ai_setup", "prompting", "chatbot", "resume_ai", "documents", "rag", "vector_db", "auth_ai", "web_app", "evaluation", "deploy_ai", "ai_capstone"],
    16: ["ai_setup", "prompting", "chatbot", "resume_ai", "documents", "rag", "vector_db", "auth_ai", "web_app", "evaluation", "agents", "multimodal", "monitoring", "security_ai", "deploy_ai", "ai_capstone"],
}

