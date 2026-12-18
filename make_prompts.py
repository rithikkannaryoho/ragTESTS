from pathlib import Path

Path("prompts").mkdir(exist_ok=True)
Path("prompts/answer_v1.txt").write_text("""Answer the question using ONLY the context below. If the context does not contain the answer, reply exactly: I don't know.
Answer in one short sentence.

Context:
{context}

Question: {question}
Answer:
""", encoding="utf-8")
Path("prompts/answer_v2.txt").write_text("""You answer questions using ONLY the context below.
Rules:
- Copy numbers, names and units exactly as written in the context. Do not round, convert or guess.
- If the context does not clearly contain the answer, reply exactly: I don't know.
- Answer in one short sentence. Do not add information the question did not ask for.

Context:
{context}

Question: {question}
Answer:
""", encoding="utf-8")
print("prompts/answer_v1.txt and prompts/answer_v2.txt created")