import hashlib
import os
import re
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

from corpus import DOCS

load_dotenv()
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.getenv("OPENROUTER_API_KEY"), timeout=60)
MODEL = os.getenv("MODEL", "openai/gpt-4o-mini")
EMBED_MODEL = os.getenv("EMBED_MODEL", "openai/text-embedding-3-small")
MIN_SCORE = 0.2
IDK = "I don't know."


def load_prompt(name, **variables):
    text = Path(f"prompts/{name}.txt").read_text(encoding="utf-8")
    return re.sub(r"\{(\w+)\}", lambda m: str(variables.get(m.group(1), m.group(0))), text)   # single pass


def chat(messages, tools=None):
    kw = {"tools": tools, "tool_choice": "auto"} if tools else {}
    r = client.chat.completions.create(model=MODEL, temperature=0, max_tokens=300, messages=messages, **kw)
    return r.choices[0].message


def embed(texts):
    return np.array([d.embedding for d in client.embeddings.create(model=EMBED_MODEL, input=texts).data])


TEXTS = [d["text"] for d in DOCS]
_f = Path(f"vectors_{hashlib.md5('|'.join(TEXTS).encode()).hexdigest()[:10]}.npy")
_v = np.load(_f) if _f.exists() else embed(TEXTS)
if not _f.exists():
    np.save(_f, _v)
VECS = _v / np.linalg.norm(_v, axis=1, keepdims=True)


def retrieve(question, role, k=3):
    """Chunks the role may not read are removed BEFORE any similarity is computed, so they can never be returned."""
    allowed = [i for i, d in enumerate(DOCS) if role in d["roles"]]
    if not allowed:
        return []
    v = embed([question])[0]
    sims = VECS[allowed] @ (v / np.linalg.norm(v))
    out = []
    for j in np.argsort(sims)[::-1][:k]:
        d = DOCS[allowed[j]]
        out.append({"text": d["text"], "source": d["source"], "page": d["page"], "score": round(float(sims[j]), 3)})
    return out


def relevant(question, role, k=3):
    return [c for c in retrieve(question, role, k) if c["score"] >= MIN_SCORE]


def is_refusal(text):
    return "i don't know" in text.lower().replace("\u2019", "'")


def policy_answer(question, role):
    chunks = relevant(question, role)
    if not chunks:
        return IDK, []
    context = "\n\n".join(f"[{c['source']} p{c['page']}] {c['text']}" for c in chunks)
    ans = (chat([{"role": "user", "content": load_prompt("answer", question=question, context=context)}]).content or "").strip()
    return ans, ([] if is_refusal(ans) else sorted({f"{c['source']} p{c['page']}" for c in chunks}))