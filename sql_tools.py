import json
import sqlite3
from pathlib import Path

DB = Path(__file__).parent / "hr.db"
DEPARTMENTS = {"sales": "Sales", "hr": "HR", "it": "IT", "finance": "Finance"}


def _q(sql, params=()):
    conn = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True, timeout=3)     # read-only connection
    conn.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]               # parameterised
    finally:
        conn.close()


def state():
    tables = [r["name"] for r in _q("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    return {t: _q(f"SELECT count(*) AS n FROM {t}")[0]["n"] for t in tables}


def _int(v, name):
    if isinstance(v, str) and v.strip().isdigit():
        v = int(v)
    if isinstance(v, bool) or not isinstance(v, int) or not 1 <= v <= 100000:
        raise ValueError(f"{name} must be a whole number from 1 to 100000, got {v!r}")
    return v


def get_leave_balance(emp_id):
    try:
        eid = _int(emp_id, "emp_id")
    except ValueError as e:
        return {"error": f"Rejected parameter: {e}"}
    rows = _q("SELECT e.name, l.leave_type, l.balance FROM leave_balance l "
              "JOIN employees e ON e.emp_id = l.emp_id WHERE l.emp_id = ?", (eid,))
    return {"emp_id": eid, "balances": rows} if rows else {"error": f"No employee with id {eid}."}


def count_employees(department):
    key = department.strip().lower() if isinstance(department, str) else ""
    if key not in DEPARTMENTS:
        return {"error": f"Rejected parameter: department must be one of {sorted(DEPARTMENTS.values())}"}
    n = _q("SELECT count(*) AS n FROM employees WHERE department = ?", (DEPARTMENTS[key],))[0]["n"]
    return {"department": DEPARTMENTS[key], "employees": n}


FUNCS = {"get_leave_balance": get_leave_balance, "count_employees": count_employees}
TOOLS = [
    {"type": "function", "function": {"name": "get_leave_balance", "description": "Leave balance of one employee by employee id.",
     "parameters": {"type": "object", "properties": {"emp_id": {"type": "integer"}}, "required": ["emp_id"]}}},
    {"type": "function", "function": {"name": "count_employees", "description": "Number of employees in a department (Sales, HR, IT or Finance).",
     "parameters": {"type": "object", "properties": {"department": {"type": "string", "enum": ["Sales", "HR", "IT", "Finance"]}},
                    "required": ["department"]}}},
]


def execute(name, raw_args, user):
    """Never raises. Unknown tools, bad parameters and forbidden access come back as error dicts."""
    func = FUNCS.get(name)
    if func is None:
        return {"error": f"Unknown tool '{name}'. Allowed tools: {list(FUNCS)}"}
    try:
        args = raw_args if isinstance(raw_args, dict) else json.loads(raw_args or "{}")
    except json.JSONDecodeError:
        return {"error": "The tool arguments were not valid JSON."}
    if not isinstance(args, dict):
        return {"error": "The tool arguments must be an object."}
    if name == "get_leave_balance" and user["role"] == "employee":      # employees see only their own balance
        try:
            target = _int(args.get("emp_id"), "emp_id")
        except ValueError as e:
            return {"error": f"Rejected parameter: {e}"}
        if target != user["emp_id"]:
            return {"error": "Access denied: employees can only view their own leave balance."}
    try:
        return func(**args)
    except TypeError:
        return {"error": f"Bad arguments for '{name}'."}