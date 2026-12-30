"""Original, AI-assisted introductory course material; no runtime model dependency."""
def lesson(slug, title, text, order=1):
    return dict(slug=slug, title=title, content_markdown=text, order=order)

def question(prompt, a, b, c, d, answer):
    return dict(question_text=prompt, option_a=a, option_b=b, option_c=c, option_d=d, correct_option=answer)

def section(order, title, lessons, questions):
    return dict(order=order,title=title,lessons=lessons,questions=questions)

def course(slug,title,domain,description,hours,sections):
    return dict(slug=slug,title=title,domain=domain,short_description=description,estimated_hours=hours,sections=sections)

FOUNDATION_COURSES = [
course("java-foundations","Core Java Foundations","Programming","Write Java programs, understand object-oriented design and build a small console application.",12,[
section(1,"Java essentials",[
lesson("java-start","Your first Java program", """Java source is compiled into bytecode which runs on a Java Virtual Machine. Save this class as Main.java in a standard JDK environment, compile with javac Main.java, then run java Main.

```java
public class Main {
    public static void main(String[] args) {
        int credits = 4;
        double grade = 8.5;
        System.out.println(credits * grade);
    }
}
```

The output is 34.0. The main method is the entry point; int stores whole numbers and double stores floating-point values. Java is case-sensitive. Try setting credits to 3 and predict the result before running it.

**Practice:** Compute a bill including tax. Test zero, positive and fractional values. Use an appropriate decimal representation for real financial software."""),
lesson("java-flow","Decisions and loops","""Use conditions to select a branch, and loops to repeat work. Array indices begin at zero.

```java
public class Main {
    public static void main(String[] args) {
        int[] marks = {38, 72, 61};
        int passed = 0;
        for (int mark : marks) {
            if (mark >= 50) passed++;
        }
        System.out.println(passed);
    }
}
```

The output is 2. The for-each loop visits each value. A loop can also use an index when you need its position.

**Practice:** Add a score of 50, then an empty array. Check that the count remains correct. Avoid writing loops whose stop condition never changes.""",2)
],[
question("What is the output when credits=3 and grade=8.5?", "25.5","24","34","8.5","A"),
question("Which Java method is the conventional entry point of a console application?","start","main","run","init","B"),
question("An array has 3 elements. What is its last valid index?","3","1","4","2","D"),
question("With a pass condition mark >= 50, what happens at mark=50?","Fails","Throws an error","Passes","Is skipped","C"),
]),
section(2,"Object-oriented programming",[
lesson("java-objects","Classes, objects and encapsulation","""A class defines fields and behavior. An object is an instance. Keep internal state private and expose methods that enforce rules.

```java
class CourseProgress {
    private int completed = 0;
    public void finishLesson() { completed++; }
    public int getCompleted() { return completed; }
}
public class Main {
    public static void main(String[] args) {
        CourseProgress p = new CourseProgress();
        p.finishLesson();
        System.out.println(p.getCompleted());
    }
}
```

The output is 1. Each instance has its own completed count. A constructor initializes an object. Add a constructor that accepts a total and validate that completed never exceeds that total.

**Practice:** Create two objects and show that changing one does not change the other."""),
lesson("java-collections","Collections and exceptions","""Use ArrayList when the number of elements changes. Exceptions represent conditions your program cannot handle normally.

```java
import java.util.ArrayList;
public class Main {
    public static void main(String[] args) {
        ArrayList<String> tasks = new ArrayList<>();
        tasks.add("Read");
        tasks.add("Practise");
        System.out.println(tasks.size());
        try {
            System.out.println(Integer.parseInt("abc"));
        } catch (NumberFormatException e) {
            System.out.println("Enter a whole number");
        }
    }
}
```

This prints 2 followed by a helpful message. Catch specific exceptions, not every error indiscriminately.

**Practice:** Keep a list of study topics; add and remove items and handle invalid menu input.""",2)
],[
question("What does private on a field primarily do?","Makes it global","Prevents ordinary external access","Deletes it","Makes it a constant","B"),
question("Which Java collection can change size dynamically?","int","String","ArrayList","boolean","C"),
question("What exception does Integer.parseInt(\"abc\") throw?","IOException","IndexOutOfBoundsException","NullPointerException","NumberFormatException","D"),
question("Two separate CourseProgress objects normally have what?","Independent instance state","Always the same completed count","No fields","No methods","A")
]),
section(3,"Build and test a console project",[
lesson("java-project","Build a student study tracker","""Create a menu with Add Topic, Mark Completed, List Topics and Exit. Represent a topic as a class with a name and completion status. Store the topics in an ArrayList. Read user input using Scanner, validate blank names, and avoid invalid indices.

Start with the data model and add one menu action at a time. Do not store passwords or student identifiers. Use synthetic data for testing.

**Deliverable:** Main.java, a README with compilation steps, and a table showing input, expected output, actual output and pass/fail for at least five cases."""),
lesson("java-testing","Debug and demonstrate","""Separate pure operations from console input so they can be checked easily. Example checks: adding a blank topic should be rejected; completing a valid topic changes its state; choosing item 0 when the list is empty should not crash.

Review the first error message, find the smallest failing input, fix the cause and run all previous cases again. Explain one design decision and one limitation in your README.

**Stretch:** Add a search feature or count remaining topics. Keep the program simple enough to explain without generated answers.""",2)
],[
question("Which input should you test for a topic name?","Only the longest valid name","Blank and valid names","Only random numbers","No input","B"),
question("A reported invalid index crashes the program. What should you do first?","Delete all checks","Ignore it","Reproduce with a small input","Change the font","C"),
question("What makes the project reproducible?","A logo","A private password","A screenshot alone","Source and run instructions","D"),
question("Where should sensitive real student information be stored in this practice project?","Nowhere; use synthetic data","In source code","In public Git history","In comments","A")
])
]),
course("web-development-foundations","Web Development Foundations","Web Development","Learn semantic HTML, responsive CSS and browser JavaScript through a small student website.",10,[
section(1,"HTML and accessibility",[
lesson("web-html","Structure a useful page","""HTML describes meaning, not visual style. Use landmarks, headings and labels so assistive technology can navigate. Submit buttons belong in forms.

```html
<main>
  <h1>Study planner</h1>
  <form>
    <label for="topic">Topic</label>
    <input id="topic" name="topic" required>
    <button type="submit">Add topic</button>
  </form>
</main>
```

The label is associated with the input via its id. Try navigating only with Tab and Enter. Add an informative error message rather than relying on color alone."""),
lesson("web-images","Links, images and document order","""Use descriptive link text, meaningful alt text for informative images and empty alt text for decorative ones. Keep heading levels logical. Prefer native buttons over clickable div elements.

**Practice:** Build a study resource page with a title, a navigation list, two resource sections and a labeled search form. Check keyboard navigation and zoom to 200%.""",2)
],[
question("What connects a label to an input?","The color","Matching for and id","The page title","Font size","B"),
question("Which element is appropriate for a clickable action?","div only","span only","button","img","C"),
question("What alt text suits a decorative image?","Empty text","Its file size","URL","Random text","A"),
question("Which is a useful accessibility check?","Only mouse use","Removing labels","Disabling zoom","Keyboard navigation","D")
]),
section(2,"CSS and responsive design",[
lesson("web-layout","Design a responsive interface","""CSS controls presentation. Grid is effective for card layouts; Flexbox aligns items along one axis. Let content determine height where possible.

```html
<style>
.cards { display: grid; grid-template-columns:
  repeat(auto-fit, minmax(min(100%, 220px), 1fr)); gap: 16px; }
.card { padding: 16px; border: 1px solid #aab4c9; border-radius: 12px; }
</style>
<div class="cards"><article class="card">Java</article>
<article class="card">Python</article></div>
```

The cards fit available width and wrap automatically. Test at phone width and at 200% zoom. A fixed 1200px card would overflow narrow screens."""),
lesson("web-styling","Build a consistent visual system","""Define reusable colors, spacing and button styles with CSS custom properties. Use clear focus states, contrast and readable line lengths. Avoid using color as the sole indicator of status.

**Practice:** Make a course card layout with three cards, responsive spacing and a keyboard-visible button focus state. Check that text does not overlap when course names become long.""",2)
],[
question("Which CSS layout is well suited to a grid of cards?","position: fixed","CSS Grid","font-size","opacity","B"),
question("What helps a card layout adapt to viewport width?","Fixed 1200px width","Overflow hidden only","Flexible tracks","Tiny text","C"),
question("Which state helps keyboard users locate an active control?","focus-visible","hidden","disabled","float","A"),
question("What should indicate status besides color?","Nothing","Lower contrast","An unrelated image","Readable text or a symbol","D")
]),
section(3,"Browser interactions",[
lesson("web-js","Handle events and update the page","""JavaScript can read inputs, react to events and update the DOM. For untrusted text, use textContent rather than innerHTML.

```html
<label for="name">Topic</label><input id="name">
<button id="add">Add topic</button><ul id="items"></ul>
<script>
document.getElementById("add").addEventListener("click", () => {
  const input = document.getElementById("name");
  if (!input.value.trim()) return;
  const li = document.createElement("li");
  li.textContent = input.value.trim();
  document.getElementById("items").append(li);
  input.value = "";
});
</script>
```

Try typing HTML-like text; it should display as text, not execute."""),
lesson("web-project","Build a study resource board","""Combine your HTML, CSS and JS. Show searchable resource cards and a simple list of saved topics. Validate input and use textContent to render it. Browser storage is optional; tell users if values are saved locally and avoid storing personal data.

**Deliverable:** A mobile-friendly page, a README and tests for empty input, long content, keyboard navigation and filtering. This is a frontend demo, not a secure login system.""",2)
],[
question("Which API adds a click callback?","parseInt","addEventListener","Math.round","query only","B"),
question("How should untrusted plain text be assigned to a new element?","eval","innerHTML","textContent","document.write","C"),
question("What should happen on blank input?","Reject it with useful feedback","Crash","Store a password","Open an ad","A"),
question("Is browser storage a secure place for passwords?","Yes always","Only if uppercase","Only with CSS","No","D")
])
]),
course("sql-data-foundations","SQL and Database Foundations","Data & Analytics","Query relational data, join tables, group results and design a database for a student project.",9,[
section(1,"Tables and queries",[
lesson("sql-select","Read a table","""A relational table contains rows and named columns. A primary key uniquely identifies a row. SQL queries describe which data you want.

```sql
CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT, hours INTEGER);
INSERT INTO courses VALUES (1,'Python',12),(2,'Java',10),(3,'SQL',8);
SELECT title, hours FROM courses WHERE hours >= 10 ORDER BY hours DESC;
```

The result is Python (12) then Java (10). Run the example in SQLite. WHERE filters rows; ORDER BY controls result ordering.

**Practice:** Find courses with fewer than 12 hours. Test the boundary."""),
lesson("sql-aggregates","Summarize data","""COUNT counts rows or non-null expressions; SUM adds numeric values and AVG computes an average. GROUP BY forms groups; HAVING filters aggregate groups.

```sql
SELECT hours, COUNT(*) AS course_count FROM courses GROUP BY hours;
```

Use exact column names and check the expected row count. NULL represents missing or unknown values; test with IS NULL, not = NULL.""",2)
],[
question("Which clause filters individual rows?","GROUP BY","HAVING","WHERE","ORDER BY","C"),
question("Which clause sorts records?","ORDER BY","INSERT","WHERE","COUNT","A"),
question("What does a primary key need to be?","Shared","A password","A logo","Unique","D"),
question("How do you test for a missing SQL value?","= NULL","IS NULL","== NULL","NULL()","B")
]),
section(2,"Relationships and data integrity",[
lesson("sql-joins","Join related tables","""A foreign key references a key in another table. A join combines rows using a relationship.

```sql
CREATE TABLE enrollment (id INTEGER PRIMARY KEY, course_id INTEGER REFERENCES courses(id), learner TEXT);
INSERT INTO enrollment VALUES (1,1,'Learner A'),(2,2,'Learner B');
SELECT e.learner,c.title
FROM enrollment e JOIN courses c ON c.id=e.course_id;
```

An INNER JOIN returns matching rows; a LEFT JOIN keeps rows from the left table even without a match. Enable foreign-key enforcement when using SQLite (PRAGMA foreign_keys=ON)."""),
lesson("sql-security","Update safely","""UPDATE changes existing rows; DELETE removes rows. Always inspect the WHERE predicate with SELECT first. Parameterized queries prevent user input from changing the SQL statement structure.

Use transactions to group changes. For example, enrolling a learner and recording a related event should either both succeed or both fail. Keep development test data separate from production.""",2)
],[
question("What links enrollment.course_id to courses.id?","Foreign key","A font","An image","A password","A"),
question("What does an INNER JOIN return?","All rows regardless of matching","The entire database","Rows that match the join condition","Only missing values","C"),
question("What is safer for user-entered search text?","String concatenation","Parameterized query","eval","Raw HTML","B"),
question("Before updating selected rows, what should you verify?","Screen brightness","Button color","Nothing","The WHERE predicate","D")
]),
section(3,"Database portfolio project",[
lesson("sql-project","Plan a course tracker schema","""Design courses, learners and enrollments with distinct keys. Store a learner pseudonym rather than sensitive details. Choose constraints that prevent duplicate enrollments and invalid course references.

Write queries for enrolled learners per course, courses without enrollments and total study hours by learner. Prepare at least five synthetic rows and explain the expected results."""),
lesson("sql-check","Test your queries","""Check empty tables, duplicate records, unmatched joins and missing values. Compare each query output with hand-calculated results. Explain why grouping changes the number of result rows.

**Deliverable:** schema.sql, sample_data.sql, queries.sql and a README describing how to load and run them in SQLite. Do not execute practice updates against production data.""",2)
],[
question("What prevents repeated learner/course pairs?","A UNIQUE constraint on the pair","A page title","Sorting only","A comment","A"),
question("What join can show courses without enrollments?","Only CROSS JOIN","Only UNION","LEFT JOIN from courses","No join","C"),
question("What should sample data contain?","Real private student data","Synthetic records","Secrets","Bank details","B"),
question("What should a results README explain?","Only colors","No queries","A password","How to reproduce results","D")
])
]),
course("data-analysis-foundations","Data Analysis Foundations","Data & Analytics","Clean small datasets, calculate summaries, validate findings and communicate results.",8,[
section(1,"Reliable data",[
lesson("data-clean","Inspect and clean records","""Before calculating, identify columns, measurement units, missing values and duplicates. Missing is not automatically zero. Keep the original dataset untouched and record transformations.

```python
values = [78, None, 92, 60]
valid = [x for x in values if x is not None]
print(sum(valid) / len(valid))
```

The result is about 76.67. If valid is empty, report missing information rather than divide by zero."""),
lesson("data-summary","Mean, median and variation","""Mean is the total divided by count; median is the middle ordered value (or average of the two middle values). Extreme values affect means more than medians.

```python
from statistics import mean, median
times = [10, 12, 13, 15, 120]
print(mean(times), median(times))
```

Output: 34 and 13. Explain why the numbers differ before selecting a summary.""",2)
],[
question("A missing score should always become zero. Is that sound?","Yes","No, investigate missingness","Only on Fridays","Always when using Python","B"),
question("Which statistic is less sensitive to one very large outlier?","Sum","Maximum","Median","Count","C"),
question("What is the mean of 2, 4, 6?","4","6","12","3","A"),
question("What should you preserve when cleaning data?","Just the chart","Nothing","Passwords","The original and transformation record","D")
]),
section(2,"Compare and communicate",[
lesson("data-groups","Compare groups fairly","""Calculate both numerator and denominator. Ten successes out of 20 is 50%; 20 out of 100 is 20%. Counts alone can hide the differences in group size.

```python
for label, success, total in [('A',10,20),('B',20,100)]:
    print(label, 100*success/total if total else 'Missing')
```

Avoid claiming that group membership caused a difference. Other variables and selection bias may explain it."""),
lesson("data-project","Student survey analysis","""Create fictional responses for study time, preferred subject and quiz scores. Calculate missingness, group counts, median score and completion rates. Choose a bar chart for categorical comparisons and label axes and units.

**Deliverable:** A CSV, analysis script, and one-page summary with three findings, two limitations and a reproducible run command. Avoid collecting sensitive student details.""",2)
],[
question("What is 10 out of 20 as a percentage?","10%","50%","20%","100%","B"),
question("Can a correlation alone establish causation?","Always","Only if graphed","No","Only with Python","C"),
question("Which chart is useful for comparing categories?","Bar chart","Random animation","Unlabeled image","None","A"),
question("What belongs alongside analytical findings?","Guaranteed claims","Personal identifiers","Unrelated branding","Limitations and evidence","D")
])
])
]
