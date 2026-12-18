import sqlite3

c = sqlite3.connect("hr.db")
c.executescript("""
DROP TABLE IF EXISTS leave_balance; DROP TABLE IF EXISTS employees;
CREATE TABLE employees (emp_id INTEGER PRIMARY KEY, name TEXT, department TEXT);
CREATE TABLE leave_balance (emp_id INTEGER, leave_type TEXT, balance INTEGER);
""")
people = [(1, "Arun", "Sales"), (2, "Priya", "HR"), (3, "Rahul", "IT"), (4, "Meena", "Finance"),
          (5, "Karthik", "Sales"), (6, "Anita", "IT"), (7, "Ravi", "Sales"), (8, "Divya", "HR"),
          (9, "Suresh", "IT"), (10, "Lakshmi", "Finance"), (11, "Vikram", "Sales"), (12, "Deepa", "HR")]
c.executemany("INSERT INTO employees VALUES (?,?,?)", people)
for emp_id, _, _ in people:
    c.execute("INSERT INTO leave_balance VALUES (?,?,?)", (emp_id, "Casual", 12 - emp_id % 6))
    c.execute("INSERT INTO leave_balance VALUES (?,?,?)", (emp_id, "Sick", 8 - emp_id % 3))
c.commit()
print("hr.db created: 12 employees, 24 leave rows")