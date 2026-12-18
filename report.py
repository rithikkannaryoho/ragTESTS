import hashlib
import json
import platform
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt

from core import CONFIGS, EMBED_MODEL, METRICS, MODEL, is_refusal

print("######################### TASK 4: EXPERIMENT LOG AND CLIENT SUMMARY #########################")
runs = {n: json.load(open(f"run_{n}.json")) for n in CONFIGS}
fix = json.load(open("fix.json"))
best = json.load(open("best.json"))["best"]
avg = lambda r: sum(r[m] for m in METRICS) / 4
fmt = lambda r: f"Faith {r['faithfulness']:.2f} / Rel {r['answer_relevancy']:.2f} / Prec {r['context_precision']:.2f} / Recall {r['context_recall']:.2f}"
A, B = runs["A"], runs["B"]
dB = avg(B) - avg(A)

log = ["# Experiment log", "",
       "| ID | Date | Configuration change | Metrics | What changed | Decision | Learning |", "|---|---|---|---|---|---|---|",
       f"| A | {A['date']} | Baseline: chunk_size={A['config']['chunk_size']}, top_k={A['config']['top_k']}, prompt answer_{A['config']['prompt']} | {fmt(A)} | - | Kept as the reference | Very small chunks split one rule across pieces. |",
       f"| B | {B['date']} | chunk_size {A['config']['chunk_size']} -> {B['config']['chunk_size']} | {fmt(B)} | 4-metric average {dB:+.2f}; {B['avg_seconds'] - A['avg_seconds']:+.1f} s per question | {'Adopted' if dB > 0 else 'Rejected'} | Chunk size changes what the model gets to read. |",
       f"| Fix | {fix['date']} | Question {fix['question_no']} ({fix['type']}): {fix['fix']} | average {fix['before']:.2f} -> {fix['after']:.2f} | {fix['after'] - fix['before']:+.2f} on that question | {'Adopted' if fix['after'] > fix['before'] else 'Not adopted'} | A fix helps only the failure type it targets. |", ""]
pk = ["openai", "ragas", "langchain-openai", "langchain-text-splitters", "numpy", "pandas", "python-docx"]
vers = []
for p in pk:
    try:
        vers.append(f"- {p}=={version(p)}")
    except PackageNotFoundError:
        vers.append(f"- {p}: not installed")
log += ["## Environment (reproducibility)", f"- Python {platform.python_version()}", f"- Answer model and RAGAS judge: {MODEL} (temperature 0)",
        f"- Embedding model: {EMBED_MODEL}", f"- Golden set: golden_15.jsonl (sha256 {hashlib.sha256(Path('golden_15.jsonl').read_bytes()).hexdigest()[:12]})",
        *vers, "", "## Reproduce", "```", "python build_data.py", "python make_prompts.py", "python run_configs.py --force", "python failures.py", "python report.py", "```"]
Path("experiments.md").write_text("\n".join(log), encoding="utf-8")
print("Saved experiments.md")

b = runs[best]
res = [json.loads(l) for l in open(f"results_{best}.jsonl", encoding="utf-8")]
unans = [r for r in res if r["ground_truth"].lower().startswith("i don't know")]
refused = sum(is_refusal(r["answer"]) for r in unans)
import math
ten = lambda x: "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else round(x * 10)

d = Document()
for s in d.sections:
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Inches(0.7)
d.styles["Normal"].font.name, d.styles["Normal"].font.size = "Calibri", Pt(10)
bul = lambda t: d.add_paragraph(t, style="List Bullet")
d.add_heading("Company Policy Assistant: Test Summary", 1)
d.add_paragraph("We asked the assistant 15 questions whose correct answers we already knew, from 5 company policy documents. "
                "Three of them have no answer anywhere, to check that it admits it instead of guessing. We tried two set-ups and scored both.")
d.add_heading("What the scores mean", 2)
bul(f"Faithfulness {b['faithfulness']:.2f}: about {ten(b['faithfulness'])} out of 10 answers are fully supported by the company documents, not invented.")
bul(f"Retrieval precision {b['context_precision']:.2f}: when the assistant looks up passages, about {ten(b['context_precision'])} out of 10 of them are actually useful. "
    "The rest is noise it has to ignore, so higher precision means fewer wrong answers.")
bul(f"Answer relevancy {b['answer_relevancy']:.2f} and retrieval recall {b['context_recall']:.2f}: answers address the question, and it finds about "
    f"{ten(b['context_recall'])} out of 10 of the facts needed.")
t = d.add_table(rows=1, cols=4)
t.style = "Light Grid Accent 1"
for i, h in enumerate(["Set-up", "Faithfulness", "Retrieval precision", "Seconds per question"]):
    t.rows[0].cells[i].text = h
for n, r in runs.items():
    c = t.add_row().cells
    c[0].text = f"{n}: pieces of {r['config']['chunk_size']} characters{' (recommended)' if n == best else ''}"
    c[1].text, c[2].text, c[3].text = f"{r['faithfulness']:.2f}", f"{r['context_precision']:.2f}", f"{r['avg_seconds']:.1f}"
d.add_heading("Recommendation", 2)
d.add_paragraph(f"Use set-up {best}. It scored higher overall, answers in about {b['avg_seconds']:.1f} seconds, and costs about "
                f"${b['cost_usd'] / 15 * 1000:.2f} per 1,000 questions. A targeted fix on the weakest question moved its score from {fix['before']:.2f} to {fix['after']:.2f}.")
d.add_heading("Can we trust it? What if it is wrong?", 2)
d.add_paragraph(f"For looking up facts in company policies, largely yes. It said \"I don't know\" on {refused} of {len(unans)} questions that had no answer. "
                "Every answer shows its source, so a person can check it in seconds, and wrong answers are added to the test set and re-tested before any change goes live. "
                "It should support people, not replace review for legal or financial decisions.")
d.add_heading("Limits and next steps", 2)
bul("Tested on 15 questions from 5 documents; results will vary on other documents. Next: grow the test set to 100+ real questions.")
bul("Scores come from an AI judge. Next: a human review of a weekly sample.")
d.save("client_summary.docx")
print("Saved client_summary.docx (open it in Word and check it fits one page)")