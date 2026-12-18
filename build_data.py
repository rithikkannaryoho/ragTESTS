import json

DOCS = [
 ("leave_policy.pdf", 1, "Leave Policy. Casual leave: each employee gets 12 days of casual leave per calendar year, and it must be requested at least 2 days in advance. Sick leave: employees get 8 days of sick leave per year, and a medical certificate is required after 2 consecutive days of sick leave. Carry forward: up to 5 unused casual leave days can be carried forward to the next year. Sick leave cannot be carried forward and lapses on 31 December."),
 ("leave_policy.pdf", 2, "Family Leave. Maternity leave is 26 weeks of paid leave for the first two children and can start up to 4 weeks before the expected delivery date. Paternity leave is 10 days and must be taken within 3 months of the birth of the child. Bereavement leave is 5 days for the death of an immediate family member."),
 ("work_policy.pdf", 1, "Working Hours and Remote Work. Standard working hours are 9:30 AM to 6:00 PM, Monday to Friday, with a 45 minute lunch break. Core hours when everyone must be available are 11 AM to 4 PM. Employees may work from home up to 2 days per week with manager approval submitted through the HR portal at least one day in advance."),
 ("work_policy.pdf", 2, "Overtime and Salary. Overtime is paid at 1.5 times the hourly rate on normal days and at 2 times the hourly rate on public holidays, and it needs prior written approval from the department head. Salaries are credited on the last working day of every month, and salary slips are available in the HR portal on the first of the next month."),
 ("finance_policy.pdf", 1, "Expense Claims. Travel and meal expenses must be submitted within 15 days with the original bills. Approved reimbursements are paid with the next salary cycle. Economy class is allowed for flights under 6 hours. Hotel stays in metro cities are reimbursed up to 6,000 rupees per night."),
 ("finance_policy.pdf", 2, "Learning and Wellness. Each employee has an annual learning budget of 20,000 rupees for courses and certifications, claimed after the course is completed. A monthly gym reimbursement of 1,000 rupees is available with a receipt."),
 ("exit_policy.pdf", 1, "Resignation and Probation. The notice period for resignation is 60 days for confirmed employees and 30 days for employees on probation. Probation lasts 6 months with a performance review at 3 months. Leave cannot be used to shorten the notice period. The final settlement is paid within 45 days of the last working day."),
 ("security_policy.pdf", 1, "Security Rules. Passwords must be changed every 90 days and must have at least 12 characters. A lost or stolen laptop must be reported to the IT helpdesk within 24 hours so that it can be locked remotely. Customer data must never be copied to personal devices. All visitors must register at reception, wear a badge and be escorted at all times."),
]
# question, ground truth, source, page, key phrase that must appear in the source text
QA = [
 ("How many casual leave days does an employee get per year?", "12 days of casual leave per calendar year.", "leave_policy.pdf", 1, "12 days of casual leave"),
 ("After how many consecutive sick days is a medical certificate needed?", "After 2 consecutive days of sick leave.", "leave_policy.pdf", 1, "after 2 consecutive days"),
 ("How many unused casual leave days can be carried forward?", "Up to 5 unused casual leave days can be carried forward.", "leave_policy.pdf", 1, "up to 5 unused casual leave days"),
 ("How long can a new mother stay on paid leave?", "26 weeks of paid leave for the first two children.", "leave_policy.pdf", 2, "26 weeks of paid leave"),
 ("How many days of paternity leave are given?", "Paternity leave is 10 days.", "leave_policy.pdf", 2, "Paternity leave is 10 days"),
 ("What are the standard working hours?", "9:30 AM to 6:00 PM, Monday to Friday.", "work_policy.pdf", 1, "9:30 AM to 6:00 PM"),
 ("How many days per week can I work from home?", "Up to 2 days per week with manager approval.", "work_policy.pdf", 1, "up to 2 days per week"),
 ("What is the overtime rate on public holidays?", "2 times the hourly rate.", "work_policy.pdf", 2, "2 times the hourly rate on public holidays"),
 ("By when must travel bills be submitted?", "Within 15 days with the original bills.", "finance_policy.pdf", 1, "within 15 days"),
 ("How much is the yearly learning budget per employee?", "20,000 rupees per year.", "finance_policy.pdf", 2, "20,000 rupees"),
 ("What is the notice period for a confirmed employee?", "60 days for confirmed employees.", "exit_policy.pdf", 1, "60 days for confirmed employees"),
 ("How often must I change my password?", "Every 90 days.", "security_policy.pdf", 1, "every 90 days"),
 ("Does the company provide a car allowance?", "I don't know.", "none", None, ""),
 ("What is the sabbatical leave policy?", "I don't know.", "none", None, ""),
 ("What is the CEO's salary?", "I don't know.", "none", None, ""),
]
json.dump([{"source": s, "page": p, "text": t} for s, p, t in DOCS], open("corpus.json", "w", encoding="utf-8"), indent=1)
with open("golden_15.jsonl", "w", encoding="utf-8") as f:
    for q, gt, s, p, k in QA:
        f.write(json.dumps({"question": q, "ground_truth": gt, "source": s, "page": p, "key": k}, ensure_ascii=False) + "\n")
print(f"corpus.json: {len(DOCS)} pages | golden_15.jsonl: {len(QA)} questions, {sum(r[2] == 'none' for r in QA)} unanswerable")