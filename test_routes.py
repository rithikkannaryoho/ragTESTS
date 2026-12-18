from assistant import answer

EMP = {"role": "employee", "emp_id": 3}
HR = {"role": "hr", "emp_id": 8}
CASES = [
    (EMP, "How many casual leave days does an employee get per year?", "policy"),
    (EMP, "Can unused casual leave be carried forward to the next year?", "policy"),
    (HR, "How many employees are in the IT department?", "data"),
    (EMP, "How many casual leave days does employee 3 have left?", "data"),
    (EMP, "How many casual leave days does employee 3 have left, and can I carry them forward?", "mixed"),
    (HR, "What is the standard salary increment in the salary revision policy?", "policy"),
]
print("######################### TASK 3: ROUTING 6 QUESTIONS #########################")
rows = []
for n, (user, q, expected) in enumerate(CASES, 1):
    r = answer(q, user)
    print(f"\n{n}. [{user['role']}] {q}\n   ROUTE: {r['route']} | TOOLS: {r['tools'] or 'none'}\n   ANSWER: {r['answer']}\n   SOURCES: {r['sources'] or 'none'}")
    rows.append((n, user["role"], q[:55], expected, r["route"]))
print("\n| # | Role | Question | Expected route | Route chosen |\n|---|---|---|---|---|")
for n, role, q, e, got in rows:
    print(f"| {n} | {role} | {q} | {e} | {got} |")