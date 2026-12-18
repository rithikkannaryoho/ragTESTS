import datetime
import json
import sys
from pathlib import Path

from core import CONFIGS, METRICS, is_refusal, run_dataset, score

print("######################### TASK 4: RAGAS FOR 2 CONFIGURATIONS #########################")
force = "--force" in sys.argv
runs = {}
for name, cfg in CONFIGS.items():
    f = Path(f"run_{name}.json")
    if f.exists() and not force:
        runs[name] = json.loads(f.read_text())
        print(f"Config {name}: loaded saved run")
        continue
    print(f"\n--- Config {name}: {cfg}")
    rows, cost = run_dataset(cfg)
    print("  scoring with RAGAS (this takes a few minutes)...")
    sc = score(rows)
    sc.to_csv(f"scores_{name}.csv", index=False)
    with open(f"results_{name}.jsonl", "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    un = [r for r in rows if r["ground_truth"].lower().startswith("i don't know")]
    runs[name] = {"config": cfg, "date": datetime.date.today().isoformat(),
                  **{m: round(float(sc[m].mean()), 3) for m in METRICS},
                  "refused": sum(is_refusal(r["answer"]) for r in un), "unanswerable": len(un),
                  "avg_seconds": round(sum(r["seconds"] for r in rows) / len(rows), 2), "cost_usd": cost}
    f.write_text(json.dumps(runs[name], indent=2))

print()
for n, r in runs.items():
    print(f"Config {n} (chunk {r['config']['chunk_size']}): faithfulness {r['faithfulness']:.2f}, ctx precision {r['context_precision']:.2f}"
          f" | answer relevancy {r['answer_relevancy']:.2f}, ctx recall {r['context_recall']:.2f}"
          f" | unanswerable refused {r['refused']}/{r['unanswerable']} | {r['avg_seconds']:.1f} s/question, ${r['cost_usd']:.4f}")
avg = lambda r: sum(r[m] for m in METRICS) / 4
best = max(runs, key=lambda n: avg(runs[n]))
Path("best.json").write_text(json.dumps({"best": best}))
print(f"\nBEST: Config {best} (average of the 4 metrics {avg(runs[best]):.2f})")