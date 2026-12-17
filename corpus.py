POLICIES = [
    ("HR-204", "Casual leave: each employee gets 12 days of casual leave per year. Request it at least 2 days in advance."),
    ("HR-205", "Sick leave: employees get 8 days of sick leave per year. A medical certificate is required after 2 consecutive days."),
    ("HR-310", "Maternity leave: 26 weeks of paid leave for the first two children, starting up to 4 weeks before delivery."),
    ("HR-311", "Paternity leave: fathers get 10 days of leave, to be taken within 3 months of the birth."),
    ("HR-420", "Harassment: report complaints to the Internal Committee. Investigations finish within 30 days and stay confidential."),
    ("HR-501", "Resignation: the notice period is 60 days for confirmed employees and 30 days for employees on probation."),
    ("FIN-110", "Expense claims: submit travel and meal bills within 15 days with original receipts."),
    ("FIN-220", "Overtime: paid at 1.5 times the hourly rate, and 2 times on public holidays, with prior written approval."),
    ("FIN-305", "Salary: credited on the last working day of every month. Salary slips appear in the HR portal."),
    ("IT-115", "Passwords: change your password every 90 days. It must have at least 12 characters and no reused passwords."),
    ("IT-240", "Laptops: report a lost or stolen laptop to the IT helpdesk within 24 hours so it can be locked remotely."),
    ("SEC-402", "Visitors: all visitors must register at reception, wear a badge and be escorted at all times."),
    ("SEC-510", "Data protection: customer data must never be copied to personal devices or personal cloud storage."),
    ("OPS-120", "Remote work: up to 2 days per week with manager approval submitted one day in advance."),
    ("OPS-330", "Working hours: 9:30 AM to 6:00 PM, Monday to Friday, with a 45 minute lunch break."),
    ("LRN-101", "Learning budget: each employee has 20,000 rupees per year for courses and certifications."),
    # filler policies, so the search has real distractors
    ("GEN-001", "Parking: two-wheeler and car parking is in the basement, and visitors park near gate 2."),
    ("GEN-002", "Cafeteria: open from 12:30 PM to 2:30 PM, and coffee is free all day."),
    ("GEN-003", "Fire drill: held every six months, and everyone must gather at the assembly point."),
    ("GEN-004", "Festival holidays: the list of 12 public holidays is published every January."),
    ("GEN-005", "Birthday celebrations: team birthdays are celebrated on the last Friday of the month."),
    ("GEN-006", "Library: the office library is open to all staff, and books can be borrowed for 14 days."),
    ("GEN-007", "ID cards: a lost ID card can be replaced at reception for a fee of 200 rupees."),
    ("GEN-008", "Gym: a monthly gym reimbursement of 1,000 rupees is available with a receipt."),
    ("GEN-009", "Travel booking: flights and hotels are booked through the company travel desk only."),
    ("GEN-010", "Guest wifi: guests can connect to the guest network, and the password changes weekly."),
]
CORPUS = "\n\n".join(f"{code}: {text}" for code, text in POLICIES)

# (question, code of the chunk that answers it, kind)
QUESTIONS = [
    ("What does HR-204 say?", "HR-204", "exact code"),
    ("Explain policy FIN-220.", "FIN-220", "exact code"),
    ("Tell me about IT-115.", "IT-115", "exact code"),
    ("What is covered in SEC-402?", "SEC-402", "exact code"),
    ("Summarise HR-420.", "HR-420", "exact code"),
    ("Do I need a doctor's note if I am unwell for several days?", "HR-205", "meaning"),
    ("Who do I tell if my work computer goes missing?", "IT-240", "meaning"),
    ("How long can new mothers stay away from work with pay?", "HR-310", "meaning"),
    ("Can I keep client files on my own phone?", "SEC-510", "meaning"),
    ("How much warning must I give before quitting?", "HR-501", "meaning"),
]