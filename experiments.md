# Experiment log

| ID | Date | Configuration change | Metrics | What changed | Decision | Learning |
|---|---|---|---|---|---|---|
| A | 2026-12-18 | Baseline: chunk_size=128, top_k=3, prompt answer_v1 | Faith 1.00 / Rel 0.83 / Prec 0.94 / Recall 1.00 | - | Kept as the reference | Very small chunks split one rule across pieces. |
| B | 2026-12-18 | chunk_size 128 -> 512 | Faith 1.00 / Rel 0.94 / Prec 1.00 / Recall 1.00 | 4-metric average +0.04; -0.2 s per question | Adopted | Chunk size changes what the model gets to read. |
| Fix | 2026-12-18 | Question 2 (Generation failure): stricter prompt (answer_v2) | average 0.94 -> 0.94 | +0.00 on that question | Not adopted | A fix helps only the failure type it targets. |

## Environment (reproducibility)
- Python 3.12.10
- Answer model and RAGAS judge: openai/gpt-4o-mini (temperature 0)
- Embedding model: openai/text-embedding-3-small
- Golden set: golden_15.jsonl (sha256 383cee023bd6)
- openai==2.54.0
- ragas==0.2.15
- langchain-openai==0.3.35
- langchain-text-splitters==0.3.11
- numpy==2.5.5
- pandas==3.1.2
- python-docx==1.2.0

## Reproduce
```
python build_data.py
python make_prompts.py
python run_configs.py --force
python failures.py
python report.py
```