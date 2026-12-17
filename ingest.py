import hashlib
import json
import os
from datetime import datetime
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from openai import OpenAI

from loader import SUPPORTED, load_document

load_dotenv()
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.getenv("OPENROUTER_API_KEY"), timeout=60)
EMBED_MODEL = os.getenv("EMBED_MODEL", "openai/text-embedding-3-small")
REGISTRY, ROLES, COLLECTION = Path("index_registry.json"), Path("roles.json"), "docs"
chroma = chromadb.PersistentClient(path="chroma_db")
splitter = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50)


def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def needs_reindex(path, registry):
    """False when the stored hash equals the current hash."""
    entry = registry.get(Path(path).name)
    return entry is None or entry["hash"] != file_hash(path)


def _load(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def _now():
    return datetime.now().isoformat(timespec="seconds")


def embed(texts):
    out = []
    for i in range(0, len(texts), 64):
        out.extend(d.embedding for d in client.embeddings.create(model=EMBED_MODEL, input=texts[i:i + 64]).data)
    return out


def build_chunks(path):
    path = Path(path)
    created = datetime.fromtimestamp(os.path.getctime(path)).date().isoformat()
    synced = _now()
    roles = ",".join(_load(ROLES, {}).get(path.name, ["employee"]))    # Chroma metadata must be a string
    items = load_document(path)
    chunks = []
    for item in items:
        for piece in splitter.split_text(item["text"]):
            chunks.append({"text": piece, "metadata": {
                "source": path.name, "page_or_section": str(item["page_or_section"]),
                "created": created, "last_synced_at": synced, "allowed_roles": roles}})
    return chunks, len(items)


def ingest_folder(folder="docs", reset=False):
    if reset:
        REGISTRY.unlink(missing_ok=True)
        try:
            chroma.delete_collection(COLLECTION)
        except Exception:
            pass
    col = chroma.get_or_create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})
    registry = _load(REGISTRY, {})
    out = {"new": [], "changed": [], "skipped": [], "failed": [], "chunks_indexed": 0}

    for path in sorted(Path(folder).iterdir()):
        if path.suffix.lower() not in SUPPORTED:
            continue
        name, is_new = path.name, path.name not in registry
        if not needs_reindex(path, registry):
            registry[name]["last_synced_at"] = _now()
            out["skipped"].append(name)
            print(f"{name} unchanged -> skipped")
            continue
        try:
            chunks, pages = build_chunks(path)
            col.delete(where={"source": name})                      # drop the old version of this file
            col.add(ids=[f"{name}-{i}" for i in range(len(chunks))],
                    documents=[c["text"] for c in chunks],
                    embeddings=embed([c["text"] for c in chunks]),
                    metadatas=[c["metadata"] for c in chunks])
        except Exception as e:
            out["failed"].append(f"{name}: {type(e).__name__}")
            print(f"{name} FAILED ({type(e).__name__}: {e})")
            continue
        registry[name] = {"hash": file_hash(path), "file_name": name, "pages": pages,
                          "created": chunks[0]["metadata"]["created"] if chunks else "", "last_synced_at": _now()}
        out["new" if is_new else "changed"].append(name)
        out["chunks_indexed"] += len(chunks)
        print(f"{name} {'new -> indexed' if is_new else 'changed -> re-indexed'} ({len(chunks)} chunks)")
        REGISTRY.write_text(json.dumps(registry, indent=2), encoding="utf-8")

    REGISTRY.write_text(json.dumps(registry, indent=2), encoding="utf-8")
    out["total_chunks"] = col.count()
    return out


if __name__ == "__main__":
    print(ingest_folder())