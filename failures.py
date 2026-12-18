import datetime
import json

import pandas as pd

from core import CONFIGS, METRICS, is_refusal, run_dataset, score

print("######################### TASK 4: FAILURE ANALYSIS #########################")
best = json.load(open("best.json"))["best"]
cfg = CONFIGS[best]
rows = [json.loads(l) for l in open(f"results_{best}.jsonl", encoding="utf-8")]
sc = pd.read_csv(f"scores_{best}.csv").set_index("idx")
is_un = lambda r: r["ground_truth"].lower().startswith("i don't know")


def mean_score(i):
    r = rows[i]
    if is_un(r):                                    # unanswerable: 1 if it refused, 0 if it made something up
        return 1.0 if is_refusal(r["answer"]) else 0.0
    v = sc.loc[i, METRICS].mean() if i in sc.index else float("nan")
    return 0.0 if pd.isna(v) else float(v)


def classify(r):
    if is_un(r):
        return "Generation failure", "answered instead of saying I don't know"
    if r["key"].lower() in " ".join(r["contexts"]).lower():
        return "Generation failure", "the right fact was retrieved but the answer is wrong or incomplete"
    return "Retrieval failure", "the right fact is not in the retrieved chunks"


FIX = {"Retrieval failure": "retrieve more chunks (top_k 3 -> 6)", "Generation failure": "stricter prompt (answer_v2)"}
worst = sorted(range(len(rows)), key=mean_score)[:3]
types = {i: classify(rows[i]) for i in worst}

table = ["| # | Question | Answer given | Expected | Score | Type | What went wrong | Fix |", "|---|---|---|---|---|---|---|---|"]
for i in worst:
    r, (t, why) = rows[i], types[i]
    table.append(f"| {i + 1} | {r['question']} | {r['answer'][:60]} | {r['ground_truth']} | {mean_score(i):.2f} | {t} | {why} | {FIX[t]} |")
open("failure_table.md", "w", encoding="utf-8").write("\n".join(table))
print(f"Config {best}. 3 worst questions:\n" + "\n".join(table))

i = worst[0]
t = types[i][0]
fixed_cfg = {**cfg, "top_k": 6} if t == "Retrieval failure" else {**cfg, "prompt": "v2"}
print(f"\nApplying ONE fix to question {i + 1} ({t}): {FIX[t]}")
new_rows, _ = run_dataset(fixed_cfg, [i])
before = mean_score(i)
print(f"\nBEFORE: {rows[i]['answer']}\nAFTER : {new_rows[0]['answer']}   (expected: {rows[i]['ground_truth']})")
if is_un(rows[i]):
    after = 1.0 if is_refusal(new_rows[0]["answer"]) else 0.0
    print(f"\nRefusal check: before {before:.0f} -> after {after:.0f}")
else:
    new = score(new_rows).iloc[0]
    after = float(new[METRICS].mean())
    print("\n| Metric | Before | After |\n|---|---|---|")
    for m in METRICS:
        print(f"| {m} | {sc.loc[i, m]:.2f} | {new[m]:.2f} |")
    print(f"| average | {before:.2f} | {after:.2f} |")
json.dump({"question_no": i + 1, "type": t, "fix": FIX[t], "before": round(before, 3), "after": round(after, 3),
           "date": datetime.date.today().isoformat()}, open("fix.json", "w"))