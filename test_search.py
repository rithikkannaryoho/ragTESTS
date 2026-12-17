from corpus import QUESTIONS
from search import CHUNKS, bm25_search, hybrid_rerank, hybrid_search, vector_search

print("######################### TASK 2: HYBRID SEARCH AND RERANKING #########################")
print(f"Chunks indexed (same set for BM25 and vector): {len(CHUNKS)}\n")

METHODS = [("BM25", bm25_search), ("Vector", vector_search), ("Hybrid", hybrid_search), ("Hybrid + rerank", hybrid_rerank)]
hits = {name: 0 for name, _ in METHODS}
kinds = {}
print(f"{'#':<3}{'Type':<12}{'Question':<58}" + "".join(f"{n:<17}" for n, _ in METHODS))
for n, (q, code, kind) in enumerate(QUESTIONS, 1):
    row = ""
    for name, fn in METHODS:
        top3 = fn(q)[:3]
        ok = any(CHUNKS[i].startswith(code + ":") for i in top3)      # is the right chunk in the top 3?
        hits[name] += ok
        kinds.setdefault((kind, name), 0)
        kinds[(kind, name)] += ok
        row += f"{'HIT' if ok else 'miss':<17}"
    print(f"{n:<3}{kind:<12}{q[:56]:<58}{row}")

total = len(QUESTIONS)
print("\nHit rate @3: " + " | ".join(f"{name} {hits[name]}/{total}" for name, _ in METHODS))
for kind in ("exact code", "meaning"):
    print(f"  {kind:<11}: " + " | ".join(f"{name} {kinds[(kind, name)]}/5" for name, _ in METHODS))