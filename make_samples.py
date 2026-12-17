import json
from pathlib import Path

import pandas as pd
import pymupdf
from docx import Document

Path("docs").mkdir(exist_ok=True)
RECT = pymupdf.Rect(50, 50, 545, 780)


def make_pdf(path, pages, scan_pages=()):
    out = pymupdf.open()
    for i, (title, lines) in enumerate(pages, 1):
        text = title + "\n\n" + "\n\n".join(lines)
        if i in scan_pages:                       # image-only page: no text layer, needs OCR
            tmp = pymupdf.open()
            tmp.new_page().insert_textbox(RECT, text, fontsize=14)
            page = out.new_page()
            page.insert_image(page.rect, pixmap=tmp[0].get_pixmap(dpi=200))
        else:
            out.new_page().insert_textbox(RECT, text, fontsize=12)
    out.save(path)


make_pdf("docs/policy.pdf", [
    ("Leave Policy", ["Each employee gets 12 days of casual leave per calendar year.",
                      "Sick leave is 8 days per year. A medical certificate is needed after 2 consecutive days."]),
    ("Working Hours", ["Standard working hours are 9:30 AM to 6:00 PM, Monday to Friday.",
                       "Employees may work from home up to 2 days per week with manager approval."]),
    ("Pay and Benefits", ["Salaries are credited on the last working day of each month.",
                          "Overtime is paid at 1.5 times the hourly rate."]),
])
make_pdf("docs/scanned.pdf", [
    ("Travel and Expense Policy", ["Travel bills must be submitted within 15 days of the trip.",
                                   "Economy class is allowed for flights under 6 hours."]),
    ("Scanned Page: Reimbursement", ["Approved expenses are paid with the next salary cycle.",
                                     "Original bills are required for every claim over 500 rupees."]),
], scan_pages=(2,))

d = Document()
d.add_heading("Employee Handbook", 0)
for h, t in [("Code of Conduct", "Employees must treat colleagues with respect and avoid conflicts of interest."),
             ("Remote Work", "Remote work needs manager approval submitted through the HR portal one day before."),
             ("Learning Budget", "Each employee has an annual learning budget of 20,000 rupees."),
             ("Exit Process", "The notice period is 60 days for confirmed employees and 30 days on probation.")]:
    d.add_heading(h, 1)
    d.add_paragraph(t)
tb = d.add_table(rows=3, cols=3)
for r, row in enumerate([["Leave Type", "Days", "Paid"], ["Casual", "12", "Yes"], ["Sick", "8", "Yes"]]):
    for c, v in enumerate(row):
        tb.cell(r, c).text = v
d.save("docs/handbook.docx")

names = ["Arun", "Priya", "Rahul", "Meena", "Karthik", "Anita", "Ravi", "Divya"]
emp = pd.DataFrame({"Name": [names[i % 8] for i in range(40)],
                    "Department": ["Sales", "HR", "IT", "Finance"] * 10,
                    "Salary": [20000 + (i * 731) % 40000 for i in range(40)],
                    "City": ["Chennai", "Pune", "Hosur", "Bengaluru"] * 10})
emp.loc[3, "City"] = None                          # an empty cell on purpose
lv = pd.DataFrame({"EmployeeID": list(range(1, 41)) * 2 // 1 if False else [i % 40 + 1 for i in range(60)],
                   "LeaveType": ["Casual", "Sick", "Casual"] * 20,
                   "Days": [1 + i % 3 for i in range(60)],
                   "Month": ["Jan", "Feb", "Mar", "Apr"] * 15})
with pd.ExcelWriter("docs/employees.xlsx") as w:
    emp.to_excel(w, sheet_name="Employees", index=False)
    lv.to_excel(w, sheet_name="Leaves", index=False)

# which roles may see which file (stored on every chunk)
json.dump({"policy.pdf": ["employee", "hr", "manager"], "scanned.pdf": ["employee", "hr", "manager"],
           "handbook.docx": ["employee", "hr", "manager"], "employees.xlsx": ["hr", "manager"]},
          open("roles.json", "w"), indent=2)
print("Created: docs/policy.pdf, docs/scanned.pdf (page 2 is an image), docs/handbook.docx, docs/employees.xlsx, roles.json")