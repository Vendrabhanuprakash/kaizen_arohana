"""Original, deterministic practice and project threads for the public courses.

Exercises are formative: they do not invalidate existing completions or credentials.
Answers stay on the server. Each activity is deliberately tied to its actual lesson.
"""

PROJECTS = {
    "complete-python-programming-course": ("Campus Study Planner", "A command-line planner that tracks study sessions, calculates progress, saves data and ships with tests.", ["Start the planner", "Make decisions", "Organize records", "Extract reusable logic", "Model the planner", "Save and recover data", "Handle larger workloads", "Test and release"]),
    "java-foundations": ("Study Session Tracker", "A Java console application that records study sessions and reports progress.", ["Build the console", "Model sessions", "Finish and verify the tracker"]),
    "web-development-foundations": ("Campus Resource Board", "An accessible, responsive web page where students can add and find study resources.", ["Make the page accessible", "Design a responsive board", "Make it interactive"]),
    "sql-data-foundations": ("Course Tracker Database", "A relational database that records courses, enrollments and progress and answers useful questions.", ["Query course data", "Link and protect records", "Test the database"]),
    "data-analysis-foundations": ("Student Survey Report", "A reproducible analysis that cleans a small survey, compares groups and communicates findings honestly.", ["Prepare reliable data", "Compare and report"]),
}


def choice(title, goal, prompt, options, answer, hint, feedback, task, code=""):
    return dict(kind="choice", title=title, goal=goal, prompt=prompt,
                options=options, answer=answer, hint=hint, feedback=feedback, task=task, code=code)


def trace(title, goal, prompt, code, answer, hint, feedback, task):
    return dict(kind="trace", title=title, goal=goal, prompt=prompt,
                code=code, answer=answer, hint=hint, feedback=feedback, task=task)


def order(title, goal, prompt, options, answer, hint, feedback, task, code=""):
    return dict(kind="order", title=title, goal=goal, prompt=prompt, options=options,
                answer=answer, hint=hint, feedback=feedback, task=task, code=code)


ACTIVITIES = {
    "installing-running-python-and-print": trace(
        "Your first terminal result", "Create the first screen of the study planner.",
        "Predict the exact single line printed by this script.",
        'title = "Campus Planner"\nprint(title + " ready")', "Campus Planner ready",
        "print displays the value of a string, not its quotes.",
        "The variable holds the project name; concatenation adds a space and the word ready.",
        "Create planner.py and print a welcome message and a one-line description. Run it locally and keep this file for the next lesson."),
    "variables-data-types-and-references": choice(
        "Choose the right data model", "Store a study session's name, minutes and done status.",
        "Which set stores the values using useful types, ready for arithmetic and decisions?",
        ['topic = "Math"; minutes = 25; done = False', 'topic = 25; minutes = "25"; done = "False"', 'topic = "Math"; minutes = True; done = 25'], 0,
        "Minutes must support arithmetic; a completed flag must be a Boolean.",
        "A string describes the topic, an integer stores minutes and a Boolean represents completion.",
        "Extend planner.py with topic, minutes and done variables. Print all three, then change minutes and predict the output."),
    "input-type-conversion-and-f-strings": trace(
        "Convert input before calculating", "Accept a session duration from the learner.",
        "The keyboard input was '35'. What single line appears?",
        'raw = "35"\nminutes = int(raw)\nprint(f"Total: {minutes + 5} min")', "Total: 40 min",
        "int converts digits in a string to an integer.",
        "Adding 5 happens numerically before the f-string formats the result.",
        "Ask for the study topic and duration with input(). Convert duration to int and print a readable session summary."),
    "operators-strings-and-augmented-assignment": trace(
        "Update the daily target", "Calculate remaining study time.",
        "What integer is printed after the second session?",
        "remaining = 90\nremaining -= 25\nremaining -= 40\nprint(remaining)", "25",
        "Each -= changes the current value, rather than the original value.",
        "90 − 25 − 40 leaves 25 minutes.",
        "Add a daily target and subtract the duration of each completed session. Display remaining minutes, including a zero-target case."),
    "booleans-comparisons-and-conditionals": choice(
        "Make a decision at the boundary", "Give meaningful feedback on the daily study goal.",
        "Which condition marks the goal reached at exactly 60 minutes and above?",
        ["minutes > 60", "minutes >= 60", "minutes == 60"], 1,
        "At exactly 60 the condition must be true; at 61 it must also be true.",
        ">= includes the boundary and all larger values.",
        "Add a goal-reached message. Test 59, 60 and 61 minutes; confirm each path produces the intended message."),
    "for-loops-and-range": trace(
        "Trace a weekly total", "Process a fixed list of study durations without repeated print statements.",
        "What final integer is printed?",
        "total = 0\nfor minutes in [15, 20, 30]:\n    total += minutes\nprint(total)", "65",
        "Start at zero and update total once per item.",
        "The loop visits three values: 0 → 15 → 35 → 65.",
        "Use a loop to total sample study durations for a week. Add one more duration and verify the totals."),
    "while-loops-and-termination": order(
        "Design a menu that can stop", "Keep the planner running until the student exits.",
        "Arrange the steps for one safe repetition of a console menu.",
        ["Handle a valid action", "Read the next menu choice", "Repeat unless the choice is exit", "Check whether the choice is exit"], [1,3,0,2],
        "Read input before checking it; handle only choices that are not exit.",
        "The loop must obtain a fresh choice each time and check exit before acting.",
        "Build a menu for Add session, View summary and Exit. Test invalid input and confirm Exit stops without another prompt."),
    "break-continue-pass-and-nested-loops": trace(
        "Skip cancelled sessions", "Ignore invalid durations and stop checking at a sentinel.",
        "What total appears?",
        "total = 0\nfor n in [20, -1, 30, 0, 50]:\n    if n < 0:\n        continue\n    if n == 0:\n        break\n    total += n\nprint(total)", "50",
        "continue skips one value; break exits the complete loop.",
        "20 and 30 are added; -1 is ignored and 0 stops the loop before 50.",
        "Add validation to the menu: ignore negative minutes and let an explicit exit command end the session loop."),
    "strings-indexing-and-slicing": trace(
        "Normalize a topic label", "Make user-entered topic names consistent.",
        "What exact string is printed?",
        'topic = "  Python Basics  "\nprint(topic.strip().lower()[:6])', "python",
        "strip removes leading/trailing spaces; the slice excludes index 6.",
        "After stripping and lowering the string, the first six characters are python.",
        "Trim topic input, reject an empty name and show a short label for long topic names."),
    "lists-methods-and-nested-lists": choice(
        "Keep every session", "Store multiple sessions instead of overwriting the last one.",
        "Which operation adds a new duration while keeping existing values?",
        ["minutes = [new_minutes]", "minutes.append(new_minutes)", "minutes.clear()"], 1,
        "A list method can add an item in place.",
        "append adds one element at the end without deleting the previous entries.",
        "Replace the single duration with a list. Add two entries, display them, and remove one by index with bounds checking."),
    "tuples-packing-and-unpacking": trace(
        "Read a fixed session record", "Keep a topic and duration together.",
        "What exact line appears?",
        'session = ("Java", 45)\ntopic, duration = session\nprint(f"{topic}: {duration}")', "Java: 45",
        "Unpacking assigns values in order.",
        "topic receives the first tuple item, duration receives the second.",
        "Store sample sessions as (topic, minutes) tuples inside your list. Unpack each record while printing the summary."),
    "dictionaries-and-nested-dictionaries": trace(
        "Update a topic's total", "Summarize time by subject instead of only one overall total.",
        "What is printed?",
        'totals = {"Python": 20}\ntotals["Python"] += 15\nprint(totals.get("Python", 0))', "35",
        "The same key points to the updated total.",
        "The original 20 is increased by 15; get returns the stored 35.",
        "Build a dictionary of minutes per topic. Use get(topic, 0) so a new topic starts at zero."),
    "sets-set-operations-and-frozensets": trace(
        "Count unique subjects", "Report how many distinct subjects were studied.",
        "What integer appears?",
        'topics = {"Python", "SQL", "Python", "Java"}\nprint(len(topics))', "3",
        "Sets remove duplicate elements.",
        "Python occurs twice in the literal but only once in the set.",
        "Use a set to calculate the unique topic count; compare it with the total session count."),
    "aliasing-copying-comprehensions-and-collections": choice(
        "Repair an accidental mutation", "Sort a report without changing the saved session order.",
        "Which expression produces a new, sorted list while leaving durations unchanged?",
        ["durations.sort()", "sorted(durations)", "durations.reverse()"], 1,
        "sort and reverse operate on the original list.",
        "sorted returns a new list, so the original ordering can remain intact.",
        "Generate a descending report using sorted. Confirm the original session order remains available for the history view."),
    "functions-parameters-arguments-and-return": trace(
        "Replace repeated calculation", "Extract the planner's total into a reusable function.",
        "What integer is printed?",
        "def remaining(goal, done):\n    return max(goal - done, 0)\nprint(remaining(60, 75))", "0",
        "max returns the larger of the difference and zero.",
        "A goal exceeded by 15 still has zero remaining minutes.",
        "Refactor the summary into functions that accept data and return results. Test without using input() inside the calculation functions."),
    "scope-and-recursion": choice(
        "Fix a scope bug", "Keep functions independent of hidden global state.",
        "Which implementation makes the result depend only on its arguments?",
        ["def add(n): return total + n", "def add(total, n): return total + n", "def add(n): global total; total += n"], 1,
        "Pass all values needed for a calculation into the function.",
        "Explicit arguments make the function easier to test and reuse.",
        "Find one function that reads a global variable. Give it a parameter instead. Check that two independent calls do not affect each other."),
    "lambdas-closures-decorators-and-type-hints": choice(
        "Sort detailed records", "Display high-duration sessions first.",
        "Which sort key gets minutes from a (topic, minutes) record?",
        ["key=lambda session: session[0]", "key=lambda session: session[1]", "key=lambda session: len(session)"], 1,
        "Tuple index 1 is the second value.",
        "Index 1 is minutes, while index 0 is the topic and len is always 2.",
        "Sort sessions by minutes using a key function and add type hints to your summary function."),
    "classes-objects-constructors-and-attributes": trace(
        "Make session objects", "Represent each session with attributes and a constructor.",
        "What is printed?",
        'class Session:\n    def __init__(self, minutes):\n        self.minutes = minutes\na = Session(30)\nb = Session(45)\nprint(a.minutes + b.minutes)', "75",
        "Each object has its own minutes attribute.",
        "The two instances hold independent values that sum to 75.",
        "Create a Session class with topic and minutes. Replace tuple creation in the menu with Session instances."),
    "encapsulation-inheritance-polymorphism-abstraction-and-composition": choice(
        "Choose a clean relationship", "Keep the planner responsible for its collection of sessions.",
        "A planner contains many sessions. Which relationship matches that design?",
        ["Planner inherits from Session", "Planner holds a list of Session objects", "Session inherits from Planner"], 1,
        "A planner has sessions; it is not itself a session.",
        "Composition expresses a has-a relationship and separates responsibilities.",
        "Create a Planner class with add_session and total_minutes methods. Prevent negative duration in one place."),
    "modules-packages-and-exception-handling": order(
        "Recover from invalid input", "Stop non-numeric keyboard input from crashing the planner.",
        "Arrange the error-handling steps when reading a duration.",
        ["Show an error and request input again if conversion fails", "Convert the entered text inside try", "Read the duration text", "Accept the converted value if valid"], [2,1,0,3],
        "Read before conversion; only accept a valid result. The error path loops back.",
        "Conversion is attempted in try; ValueError is handled before accepting successful input.",
        "Separate your model and menu into two files. Catch ValueError specifically and test letters, an empty input, zero and a positive integer."),
    "files-json-csv-and-stdlib-modules": order(
        "Keep data between launches", "Persist session records safely as JSON.",
        "Arrange the steps for saving session data.",
        ["Serialize the records to a JSON file", "Validate the records", "Load the saved file and verify its content", "Convert Session objects to dictionaries"], [1,3,0,2],
        "Validate first, then convert custom objects into JSON-supported values.",
        "JSON stores standard data structures; a round-trip test confirms the saved representation can be read.",
        "Create save/load functions. Keep a backup before overwriting and handle missing or invalid JSON with a clear message."),
    "iterators-generators-and-context-managers": trace(
        "Read sessions lazily", "Process longer histories without copying them unnecessarily.",
        "What is printed?",
        "durations = (n for n in [10, 20, 30])\nnext(durations)\nprint(sum(durations))", "50",
        "next consumes the first item from the generator.",
        "Only 20 and 30 remain when sum consumes the generator.",
        "Use a generator expression to total filtered sessions. Use with open(...) when reading a saved history file."),
    "cpython-execution-memory-and-concurrency": choice(
        "Pick a workload strategy", "Choose the simplest implementation for a small local planner.",
        "The planner totals 100 records instantly. What is the best first design?",
        ["Create one thread for every record", "Use a simple loop and measure performance before optimizing", "Share and modify the same total from multiple threads"], 1,
        "Concurrency adds complexity and may not improve a tiny calculation.",
        "A simple measured solution is easier to reason about. Optimize only if evidence shows a real bottleneck.",
        "Time a summary on a larger synthetic history, note the result, and explain whether concurrency is justified."),
    "clean-code-pep8-logging-and-testing": choice(
        "Find the missing test", "Verify the planner around its edge cases.",
        "Which set is the best start for testing the remaining(goal, done) function?",
        ["Only remaining(60, 30)", "Below goal, exactly at goal, above goal, and zero goal", "Only a visual screenshot"], 1,
        "The most interesting behavior occurs around boundaries.",
        "Boundary tests catch errors such as negative remaining time or an incorrect equality condition.",
        "Add unit tests for total calculation, invalid entries and a JSON save/load round trip. Fix failures before continuing."),
    "version-control-security-packaging-and-deployment": order(
        "Ship a reproducible project", "Publish a tested planner that another student can run.",
        "Arrange the release checklist.",
        ["Run the tests from a clean checkout", "Write setup and usage instructions", "Commit source, tests and README without secrets or private data", "Share the repository and describe its limitations"], [1,2,0,3],
        "Document and commit before attempting a clean checkout.",
        "A release is reproducible when the committed code and instructions work in a fresh environment.",
        "Finish the Campus Study Planner: include sample data, a README, test instructions and one screenshot of real output. Do not publish actual student details."),

    "java-start": trace(
        "Launch the tracker", "Create a typed console program and calculate a session total.",
        "Predict the printed integer.",
        'int first = 25;\nint second = 35;\nSystem.out.println(first + second);', "60",
        "Both variables are int, so + performs arithmetic.",
        "25 and 35 add to 60. If they were strings, + could concatenate instead.",
        "Create Main.java with a main method. Print the tracker name and total minutes. Compile with javac Main.java, run java Main, and change one value to verify the result."),
    "java-flow": trace(
        "Trace the weekly goal", "Use conditions and loops for a running study total.",
        "What does the loop print at the end?",
        'int total = 0;\nfor (int m : new int[]{20, 30, 15}) {\n    if (m >= 20) total += m;\n}\nSystem.out.println(total);', "50",
        "Only durations at least 20 are added.",
        "20 and 30 pass the condition. 15 does not.",
        "Add a menu with a loop and a switch or if/else. Use Scanner to accept durations and an exit option. Test invalid and boundary values."),
    "java-objects": choice(
        "Protect session state", "Create a Session class that rejects invalid durations.",
        "Which design best prevents an invalid minutes value from being set directly?",
        ["public int minutes; let every caller change it", "private int minutes; validate it in the constructor and any setter", "static int minutes; share it across all sessions"], 1,
        "Each session needs independent state and controlled updates.",
        "Private instance fields with validation protect each object's invariants.",
        "Create Session.java with private topic and minutes fields, constructor validation and getters. Create two objects in Main and confirm their values remain independent."),
    "java-collections": choice(
        "Repair an input failure", "Store a growing list of sessions and recover from invalid input.",
        "What should happen if Integer.parseInt receives \"abc\"?",
        ["Catch NumberFormatException and ask for another value", "Catch nothing and terminate the tracker", "Add zero minutes silently"], 0,
        "Integer.parseInt throws a specific exception for non-numeric text.",
        "A clear error and retry preserve data integrity without inventing values.",
        "Use ArrayList<Session> for stored sessions. Read a line, validate it and catch NumberFormatException. Test empty input, letters and a valid number."),
    "java-project": order(
        "Connect the pieces", "Build one complete console workflow.",
        "Place the steps for recording a new study session in a safe order.",
        ["Construct a Session", "Read the topic and duration", "Add the Session to the ArrayList", "Validate the input"], [1,3,0,2],
        "Never add a record that has not been validated.",
        "Reading, validating, constructing and storing creates a consistent workflow.",
        "Implement Add, List, Total and Exit in your tracker. Reuse the Session model and ArrayList. Verify two additions and an invalid duration."),
    "java-testing": choice(
        "Find the best demonstration", "Make the study tracker reproducible for a reviewer.",
        "Which evidence demonstrates the application works beyond the happy path?",
        ["A screenshot of the title screen", "A working run with valid sessions, an invalid input, total verification and exit", "The source code copied into a document without running it"], 1,
        "Test the failures as well as the normal workflow.",
        "A repeatable run and expected results demonstrate both functionality and error handling.",
        "Write a README with compile/run instructions and a test table. Record inputs and expected outputs, then demonstrate the complete tracker using synthetic study records."),

    "web-html": choice(
        "Make a keyboard-friendly form", "Start the resource board with meaningful HTML.",
        "Which markup gives a text input an accessible name and allows keyboard submission?",
        ['<label for="title">Title</label><input id="title" name="title"><button type="submit">Add</button>', '<div>Title</div><input><span>Add</span>', '<input placeholder="Title"><div onclick="add()">Add</div>'], 0,
        "Use a real label associated with the input and a real button inside a form.",
        "Associated labels and semantic controls support keyboard navigation and assistive technology.",
        "Build index.html with main, a heading, a resource form and a list. Test keyboard navigation using Tab and Enter."),
    "web-images": choice(
        "Describe useful images", "Add resources without making the board inaccessible.",
        "A diagram teaches the difference between HTML and CSS. Which alt text is useful?",
        ['alt="" for every image', 'alt="image123.png"', 'alt="HTML provides structure; CSS controls the page appearance"'], 2,
        "Describe the information conveyed, not the filename.",
        "Informative images need meaningful alternatives. Purely decorative images can use empty alt text.",
        "Add a resource link and meaningful image alt text. Check headings follow document order and link labels describe their destination."),
    "web-layout": choice(
        "Design for narrow screens", "Create cards that adapt without horizontal scrolling.",
        "Which CSS Grid rule permits cards to shrink on a narrow device?",
        ["grid-template-columns: repeat(3, 400px);", "grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr));", "width: 1200px;"], 1,
        "Avoid a fixed total width; the minimum must fit the container.",
        "auto-fit creates as many columns as fit, and min(100%, 240px) prevents a narrow container from overflowing.",
        "Create a flexible resource grid. Test at 320px, 768px and desktop width and check that no horizontal scroll appears."),
    "web-styling": choice(
        "Make controls consistent", "Give the resource board a small, usable design system.",
        "Which change improves keyboard usability without relying only on color?",
        ["Remove all focus outlines", "Add a visible :focus-visible outline and descriptive button labels", "Make all buttons gray and remove labels"], 1,
        "Keyboard users need to see which control has focus.",
        "A clear focus outline and descriptive label support navigation and comprehension.",
        "Define CSS variables for spacing and colors, then style buttons and form fields. Verify text contrast and visible keyboard focus."),
    "web-js": order(
        "Add a resource without reloading", "Connect the form to a live list.",
        "Arrange the steps in a submit event handler.",
        ["Create a list item using textContent", "Read and trim the input", "Prevent the default form navigation", "Validate the value and show an error if empty", "Append the item and clear the field"], [2,1,3,0,4],
        "Prevent navigation before handling form values; use textContent instead of injecting raw HTML.",
        "Validating before appending prevents empty resources, and textContent treats user input as text.",
        "Implement the event handler in script.js. Test adding a resource, submitting whitespace, and entering literal HTML characters safely."),
    "web-project": choice(
        "Prepare the board for real use", "Finish an interactive resource board and verify it on mobile.",
        "Which feature should be tested before calling the board complete?",
        ["Only the desktop hero image", "Adding, filtering and removing resources, keyboard use and mobile layout", "A random animation unrelated to the resources"], 1,
        "The main user actions matter more than decorative effects.",
        "Functional flows, keyboard access and responsiveness provide evidence the board is useful.",
        "Add search and remove actions, save resource records in localStorage where available, and write a README describing the feature, limitations and manual test cases."),

    "sql-select": trace(
        "Read the course catalogue", "Query a real table for courses matching an hours threshold.",
        "What title appears first? Enter just the title.",
        "SELECT title FROM courses\nWHERE hours >= 8\nORDER BY hours DESC;\n-- Rows: Python 12, Java 10, SQL 8", "Python",
        "Filter first, then sort from largest hours to smallest.",
        "All three rows qualify, and 12 hours is the largest.",
        "Create the courses table and insert three synthetic records. Write separate queries for minimum hours, exact title and descending hours."),
    "sql-aggregates": trace(
        "Calculate enrolment counts", "Summarize the course tracker by course ID.",
        "What count appears for course_id = 2?",
        "SELECT course_id, COUNT(*) AS total\nFROM enrollments GROUP BY course_id;\n-- course_id values: 1, 2, 2, 3, 2", "3",
        "COUNT(*) counts all rows belonging to a group.",
        "Three rows have course_id 2.",
        "Create a small enrollments table and write COUNT and GROUP BY queries. Compare counts against the input records manually."),
    "sql-joins": choice(
        "Keep courses with no enrollments", "Produce a report including newly created courses.",
        "Which join includes courses even when they have no matching enrollment?",
        ["courses INNER JOIN enrollments", "courses LEFT JOIN enrollments", "enrollments INNER JOIN courses"], 1,
        "Keep the table on the left and include unmatched rows.",
        "A LEFT JOIN keeps all course rows and uses NULL for missing matches.",
        "Join courses to enrollments on course ID. Add a course with no enrollments and confirm it appears with a zero count using COUNT(enrollments.id)."),
    "sql-security": choice(
        "Prevent a destructive update", "Change only one intended record.",
        "Which statement updates only the row with ID 4?",
        ["UPDATE courses SET hours = 12;", "UPDATE courses SET hours = 12 WHERE id = 4;", "DELETE FROM courses;"], 1,
        "A targeted WHERE clause limits the affected rows.",
        "Without WHERE, UPDATE affects every row in the table. In application code, bind inputs as parameters.",
        "Practice in a disposable database. Preview the target with SELECT, perform a parameterized update in a transaction and verify the affected row before commit."),
    "sql-project": order(
        "Design related tables", "Create the course tracker schema with referential integrity.",
        "Arrange the schema setup and reporting steps.",
        ["Insert enrollment rows referencing existing courses", "Create courses with a primary key", "Run a join report", "Create enrollments with a foreign key"], [1,3,0,2],
        "The referenced table and its records must exist before dependent data is inserted.",
        "Create parent, then child; insert valid records before querying relationships.",
        "Write schema.sql for students, courses and enrollments. Enable SQLite foreign keys, add unique constraints and create fictional sample records."),
    "sql-check": choice(
        "Verify a zero-count report", "Test the database with edge cases before publishing.",
        "What should you include when testing a course enrollment report?",
        ["Only courses with one enrollment", "Courses with zero, one and multiple enrollments plus an invalid foreign-key insert", "Only a screenshot of the query editor"], 1,
        "Check unmatched rows, repeated rows and database integrity.",
        "The three counts exercise join/group logic; an invalid child insert verifies foreign-key enforcement.",
        "Save a reports.sql file with at least three useful queries and a small test dataset. Record expected result rows and document how to reproduce them."),

    "data-clean": trace(
        "Handle missing scores", "Clean the sample survey without treating missing values as zero.",
        "How many valid observations remain?",
        "scores = [75, None, 88, 60, None]\nvalid = [x for x in scores if x is not None]\nprint(len(valid))", "3",
        "None represents missing data, not a numeric score.",
        "Three observed values remain after the two missing entries are excluded.",
        "Create a synthetic survey CSV with topic, score and study minutes. Preserve raw.csv, create a cleaned version and document missing values and duplicate decisions."),
    "data-summary": trace(
        "Choose a representative summary", "Understand how extreme values change the mean.",
        "For these five sorted scores, enter the median.",
        "scores = [1, 40, 50, 60, 100]", "50",
        "With an odd number of sorted values, the middle is the median.",
        "The third value is 50; the mean can move more when extreme values change.",
        "Calculate count, mean, median and spread for your cleaned survey. Compare the report before and after adding an extreme observation; explain the impact."),
    "data-groups": choice(
        "Compare groups without misleading readers", "Evaluate whether two groups can be fairly compared.",
        "Group A has 2 observations and average 90; Group B has 100 observations and average 78. What should you report?",
        ["A is definitely better", "Report both averages and sample sizes, and explain uncertainty", "Remove group B because the average is lower"], 1,
        "An average based on very few observations may not be representative.",
        "Sample sizes and variability matter. The observed difference alone does not establish causation.",
        "Group survey records by topic. Report sample sizes and medians, identify small groups, and avoid causal conclusions from observational data."),
    "data-project": order(
        "Publish a trustworthy analysis", "Turn the survey into a reproducible student report.",
        "Arrange the steps from raw data to a conclusion.",
        ["Write limitations and a supported conclusion", "Preserve the raw data and define the question", "Clean and document transformations", "Calculate summaries and create a labeled chart", "Check calculations against the cleaned data"], [1,2,3,4,0],
        "Start with a question and raw data, verify calculations before drawing conclusions.",
        "A reproducible workflow links every result to documented input and validation.",
        "Deliver the cleaned CSV, analysis script, labeled chart and a short report. Include sample size, missing data and limitations; do not publish personal survey responses."),
}


def get_activity(course_slug, lesson_slug):
    if course_slug not in PROJECTS:
        return None
    return ACTIVITIES.get(lesson_slug)


def check_answer(activity, answer):
    """Use strict, deterministic checking; accepting formatting differences for traces."""
    if activity["kind"] == "trace":
        return str(answer).strip() == activity["answer"]
    if activity["kind"] == "choice":
        return str(answer) == str(activity["answer"])
    if activity["kind"] == "order":
        return isinstance(answer, list) and [str(x) for x in answer] == [str(x) for x in activity["answer"]]
    return False
