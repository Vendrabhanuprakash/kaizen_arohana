"""Opt-in external Judge0/Piston runner (same provider pattern as Mock149).

No learner source is executed by the Django process. SQL uses only a disposable
in-memory database, a read-only authorizer, and a VM instruction budget.
"""
import os
import sqlite3
import requests

LANG_IDS = {"python": 71, "java": 62}
PISTON_LANGS = {"python": ("python", "3.10.0"), "java": ("java", "15.0.2")}
MAX_OUTPUT = 6000


def sandbox_configured():
    provider = os.getenv("SANDBOX_PROVIDER", "").lower()
    return (provider == "judge0" and bool(os.getenv("JUDGE0_API_URL"))) or (
        provider == "piston" and bool(os.getenv("PISTON_API_URL"))
    )


def execute_external(language, code, stdin):
    provider = os.getenv("SANDBOX_PROVIDER", "").lower()
    if language not in LANG_IDS or not sandbox_configured():
        raise ValueError("External sandbox is not configured")
    headers = {"Content-Type": "application/json"}
    if provider == "judge0":
        key = os.getenv("JUDGE0_API_KEY")
        if key:
            headers.update({"X-RapidAPI-Key": key, "X-Auth-Token": key})
        response = requests.post(
            os.environ["JUDGE0_API_URL"].rstrip("/") + "/submissions",
            params={"base64_encoded": "false", "wait": "true"}, headers=headers,
            json={"source_code": code, "language_id": LANG_IDS[language], "stdin": stdin,
                  "cpu_time_limit": 2, "memory_limit": 128000, "enable_network": False},
            timeout=(3, 12), allow_redirects=False,
        )
        response.raise_for_status()
        data = response.json()
        output = data.get("stdout") or ""
        error = data.get("compile_output") or data.get("stderr") or data.get("message") or ""
        passed = data.get("status", {}).get("id") == 3
        if not passed and not error:
            error = data.get("status", {}).get("description", "Execution did not complete")
    else:
        runtime, version = PISTON_LANGS[language]
        response = requests.post(
            os.environ["PISTON_API_URL"].rstrip("/") + "/execute", headers=headers,
            json={"language": runtime, "version": version, "files": [{"content": code}],
                  "stdin": stdin, "run_timeout": 3000, "compile_timeout": 10000,
                  "run_memory_limit": 128000000, "compile_memory_limit": 256000000},
            timeout=(3, 15), allow_redirects=False,
        )
        response.raise_for_status()
        data = response.json()
        compile_result, run_result = data.get("compile") or {}, data.get("run") or {}
        passed = not compile_result.get("code") and run_result.get("code") == 0
        output = run_result.get("stdout") or ""
        error = compile_result.get("stderr") or run_result.get("stderr") or ""
        if not passed and not error:
            error = "Execution did not complete"
    return {"status": "ok" if passed else "error", "output": str(output)[:MAX_OUTPUT], "error": str(error)[:MAX_OUTPUT]}


def query_sample_database(code):
    """The database contains fixed synthetic training records, never student data."""
    conn = sqlite3.connect(":memory:")
    try:
        conn.executescript("""
        CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT, hours INTEGER);
        INSERT INTO courses VALUES (1,'Python',12),(2,'Java',10),(3,'SQL',8),(4,'Web',10);
        CREATE TABLE enrollments (id INTEGER PRIMARY KEY, course_id INTEGER, student TEXT);
        INSERT INTO enrollments VALUES (1,1,'A'),(2,2,'B'),(3,2,'C'),(4,3,'D'),(5,2,'E');
        """)
        conn.execute("PRAGMA query_only=ON")
        # Only reads, selects and a curated set of pure aggregate/string functions.
        allowed_functions = {"count", "sum", "avg", "min", "max", "round", "coalesce",
                             "ifnull", "nullif", "lower", "upper", "length", "abs", "substr", "trim"}
        def authorize(action, arg1, arg2, database, trigger):
            if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ):
                return sqlite3.SQLITE_OK
            if action == sqlite3.SQLITE_FUNCTION and (arg2 or "").lower() in allowed_functions:
                return sqlite3.SQLITE_OK
            return sqlite3.SQLITE_DENY
        conn.set_authorizer(authorize)
        remaining = 100
        def budget():
            nonlocal remaining
            remaining -= 1
            return int(remaining <= 0)
        conn.set_progress_handler(budget, 1000)
        conn.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 20000)
        conn.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH, 8000)
        cursor = conn.execute(code)
        if cursor.description is None:
            return {"status": "error", "output": "", "error": "Use a single read-only SELECT query."}
        headings = [col[0] for col in cursor.description]
        rows = cursor.fetchmany(101)
        rendered = [" | ".join(headings)] + [" | ".join("NULL" if x is None else str(x) for x in row) for row in rows[:100]]
        if len(rows) > 100:
            rendered.append("… First 100 rows shown")
        return {"status": "ok", "output": "\n".join(rendered)[:MAX_OUTPUT], "error": ""}
    except (sqlite3.Error, ValueError):
        return {"status": "error", "output": "", "error": "Query could not run. Use one SELECT statement on courses or enrollments with supported functions."}
    finally:
        conn.close()
