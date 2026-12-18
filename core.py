import hashlib
import json
import os
import re
import time
from pathlib import Path

import numpy as np
import pandas as pd
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from openai import OpenAI

load_dotenv()
BASE, KEY = "https://openrouter.ai/api/v1", os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("MODEL", "openai/gpt-4o-mini")
EMBED_MODEL = os.getenv("EMBED_MODEL", "openai/text-embedding-3-small")
PRICE_IN, PRICE_OUT, PRICE_EMBED = 0.15, 0.60, 0.02          # USD per 1M tokens
METRICS = ["faithfulness", "answer_relevancy", "context_precision", "context_recall"]
CONFIGS = {"A": dict(chunk_size=128, top_k=3, prompt="v1"),
           "B": dict(chunk_size=512, top_k=3, prompt="v1")}      # the ONLY change is the chunk size
client = OpenAI(base_url=BASE, api_key=KEY, timeout=60)
USAGE = {"in": 0, "out": 0, "embed": 0}


def cost():
    return (USAGE["in"] * PRICE_IN + USAGE["out"] * PRICE_OUT + USAGE["embed"] * PRICE_EMBED) / 1e6


def is_refusal(t):
    return "i don't know" in t.lower().replace("\u2019", "'")


def load_prompt(name, **v):
    text = Path(f"prompts/{name}.txt").read_text(encoding="utf-8")
    return re.sub(r"\{(\w+)\}", lambda m: str(v.get(m.group(1), m.group(0))), text)   # single pass


def embed(texts):
    out = []
    for i in range(0, len(texts), 64):
        r = client.embeddings.create(model=EMBED_MODEL, input=texts[i:i + 64])
        out.extend(d.embedding for d in r.data)
        if r.usage:
            USAGE["embed"] += r.usage.total_tokens
    return np.array(out)


def chat(prompt):
    r = client.chat.completions.create(model=MODEL, temperature=0, max_tokens=200,
                                       messages=[{"role": "user", "content": prompt}])
    if r.usage:
        USAGE["in"] += r.usage.prompt_tokens
        USAGE["out"] += r.usage.completion_tokens
    return (r.choices[0].message.content or "").strip()


_IDX = {}


def get_index(chunk_size):
    if chunk_size not in _IDX:
        splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=min(30, chunk_size // 5))
        chunks = [{"text": p, "source": d["source"], "page": d["page"]}
                  for d in json.load(open("corpus.json", encoding="utf-8")) for p in splitter.split_text(d["text"])]
        f = Path(f"vec_{hashlib.md5('|'.join(c['text'] for c in chunks).encode()).hexdigest()[:10]}.npy")
        v = np.load(f) if f.exists() else embed([c["text"] for c in chunks])
        if not f.exists():
            np.save(f, v)
        _IDX[chunk_size] = (chunks, v / np.linalg.norm(v, axis=1, keepdims=True))
    return _IDX[chunk_size]


def retrieve(q, cfg):
    chunks, vecs = get_index(cfg["chunk_size"])
    v = embed([q])[0]
    top = np.argsort(vecs @ (v / np.linalg.norm(v)))[::-1][:cfg["top_k"]]
    return [chunks[i] for i in top]


def ask(q, cfg):
    t0 = time.perf_counter()
    ctx = retrieve(q, cfg)
    context = "\n\n".join(f"[{c['source']} p{c['page']}] {c['text']}" for c in ctx)
    ans = chat(load_prompt(f"answer_{cfg['prompt']}", question=q, context=context))
    return {"answer": ans, "contexts": [c["text"] for c in ctx],
            "sources": sorted({f"{c['source']} p{c['page']}" for c in ctx}), "seconds": round(time.perf_counter() - t0, 2)}


def load_golden():
    return [json.loads(l) for l in open("golden_15.jsonl", encoding="utf-8")]


def run_dataset(cfg, indices=None):
    golden = load_golden()
    indices = list(range(len(golden))) if indices is None else indices
    get_index(cfg["chunk_size"])
    for k in USAGE:
        USAGE[k] = 0
    rows = []
    for i in indices:
        g = golden[i]
        try:
            r = ask(g["question"], cfg)
        except Exception as e:
            raise SystemExit(f"STOPPED at question {i + 1}: {type(e).__name__}: {str(e)[:150]}. Fix the cause (credits/network) and run again.")
        rows.append({"idx": i, "question": g["question"], "ground_truth": g["ground_truth"], "key": g["key"],
                     "source": g["source"], **r})
        print(f"  {len(rows)}/{len(indices)}  {r['seconds']:.1f}s  {g['question'][:60]}")
    return rows, round(cost(), 5)


def score(rows, tries=4):
    """RAGAS on the answerable questions only. Retries incomplete rows and never returns silent NaNs."""
    rows = [r for r in rows if not r["ground_truth"].lower().startswith("i don't know")]
    out = pd.DataFrame({"idx": [r["idx"] for r in rows]}).set_index("idx")
    for m in METRICS:
        out[m] = np.nan
    if not rows:
        return out.reset_index()
    from langchain_openai import ChatOpenAI, OpenAIEmbeddings
    from ragas import EvaluationDataset, evaluate
    from ragas.embeddings import LangchainEmbeddingsWrapper
    from ragas.llms import LangchainLLMWrapper
    from ragas.metrics import Faithfulness, LLMContextPrecisionWithReference, LLMContextRecall, ResponseRelevancy
    from ragas.run_config import RunConfig

    # max_tokens is the key fix: without it OpenRouter reserves the model's full output limit per request (402)
    llm = LangchainLLMWrapper(ChatOpenAI(model=MODEL, base_url=BASE, api_key=KEY, temperature=0,
                                         max_tokens=800, max_retries=2))
    emb = LangchainEmbeddingsWrapper(OpenAIEmbeddings(model=EMBED_MODEL, base_url=BASE, api_key=KEY,
                                                      check_embedding_ctx_length=False))
    metrics = [Faithfulness(), ResponseRelevancy(strictness=1), LLMContextPrecisionWithReference(), LLMContextRecall()]
    keys = (("faithfulness", "faith"), ("answer_relevancy", "relevan"),
            ("context_precision", "precision"), ("context_recall", "recall"))
    pending = list(range(len(rows)))
    for attempt in range(tries):
        if not pending:
            break
        if attempt:
            print(f"  RAGAS: {len(pending)} rows incomplete, waiting 60 s ({attempt}/{tries - 1})")
            time.sleep(60)
        sub = [rows[i] for i in pending]
        ds = EvaluationDataset.from_list([{"user_input": r["question"], "retrieved_contexts": r["contexts"],
                                           "response": r["answer"], "reference": r["ground_truth"]} for r in sub])
        df = evaluate(ds, metrics=metrics, llm=llm, embeddings=emb,
                      run_config=RunConfig(timeout=180, max_workers=2, max_retries=5), show_progress=False).to_pandas()
        for j, r in enumerate(sub):
            for name, key in keys:
                col = [c for c in df.columns if key in c.lower()]
                if col and pd.notna(df[col[0]].iloc[j]):
                    out.loc[r["idx"], name] = float(df[col[0]].iloc[j])
        pending = [i for i in pending if out.loc[rows[i]["idx"], METRICS].isna().any()]
    if out[METRICS].isna().all().any():
        raise SystemExit("RAGAS failed for a whole metric (usually credits or rate limit). Wait 2 minutes and run again.")
    return out.reset_index()