import chromadb

col = chromadb.PersistentClient(path="chroma_db").get_collection("docs")
metas = col.get(include=["metadatas"])["metadatas"]
need = {"source", "page_or_section", "created", "last_synced_at", "allowed_roles"}
print("Chunks stored:", col.count(), "| with all 5 metadata fields:", sum(need <= set(m) for m in metas))
seen = set()
for m in metas:
    if m["source"] not in seen:
        seen.add(m["source"])
        print(m)