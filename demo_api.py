import time

import requests
from docx import Document

BASE = "http://127.0.0.1:8000"


def run(reset=False):
    t0 = time.perf_counter()
    r = requests.post(f"{BASE}/ingest", params={"reset": str(reset).lower()})
    ms = (time.perf_counter() - t0) * 1000
    print(f"POST /ingest -> {r.status_code} {r.json()}  (returned in {ms:.0f} ms)")
    tid = r.json()["task_id"]
    while True:
        s = requests.get(f"{BASE}/ingest/{tid}").json()
        if s["status"] == "SUCCESS":
            return s["result"]
        if s["status"] == "FAILURE":
            raise SystemExit(f"Task failed: {s['error']}")
        time.sleep(1)


res = run(reset=True)
print(f"Run 1: indexed {len(res['new']) + len(res['changed'])} files, {res['chunks_indexed']} chunks\n")

res = run()
print(f"Run 2: {len(res['skipped'])} unchanged -> skipped\n")

d = Document("docs/handbook.docx")                    # change exactly one file
d.add_heading("Update", 1)
d.add_paragraph("New rule: employees must complete the security training every year.")
d.save("docs/handbook.docx")
res = run()
print(f"Run 3 ({len(res['changed'])} changed): re-indexed {len(res['changed'])} file "
      f"({res['chunks_indexed']} chunks) | skipped {len(res['skipped'])}")