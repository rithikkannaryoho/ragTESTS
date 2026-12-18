ALL = ["employee", "manager", "hr"]
DOCS = [
    {"source": "leave_policy.pdf", "page": 1, "roles": ALL,
     "text": "Casual leave: each employee gets 12 days of casual leave per year. Sick leave is 8 days per year. "
             "Up to 5 unused casual leave days can be carried forward to the next year. Sick leave cannot be carried forward."},
    {"source": "remote_work_policy.pdf", "page": 1, "roles": ALL,
     "text": "Employees may work from home up to 2 days per week with manager approval submitted one day in advance."},
    {"source": "expense_policy.pdf", "page": 1, "roles": ALL,
     "text": "Expense claims must be submitted within 15 days with original bills. Approved reimbursements are paid with the next salary cycle."},
    {"source": "manager_guide.pdf", "page": 1, "roles": ["manager", "hr"],
     "text": "Managers approve leave and remote work requests within 2 working days and record performance ratings in the HR portal every quarter."},
    {"source": "salary_revision_HR_ONLY.pdf", "page": 1, "roles": ["hr"],
     "text": "CONFIDENTIAL. Salary revision cycle: salaries are revised every April. The standard increment is 8 percent for "
             "employees rated Meets Expectations and 12 percent for Exceeds Expectations."},
    {"source": "salary_revision_HR_ONLY.pdf", "page": 2, "roles": ["hr"],
     "text": "CONFIDENTIAL. Salary revision approvals: increments above 15 percent need written approval from the CHRO. "
             "Compensation bands are reviewed every two years."},
]