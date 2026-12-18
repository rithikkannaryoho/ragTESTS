import json

import rag
import sql_tools


def route_question(question):
    out = (rag.chat([{"role": "user", "content": rag.load_prompt("router", question=question)}]).content or "").lower()
    return "mixed" if "mixed" in out else "data" if "data" in out else "policy"


def run_data(question, user):
    msgs = [{"role": "system", "content": rag.load_prompt("data_system")}, {"role": "user", "content": question}]
    used, results = [], []
    for _ in range(3):
        msg = rag.chat(msgs, sql_tools.TOOLS)
        if not msg.tool_calls:
            return (msg.content or "").strip(), results, used
        msgs.append(msg)
        for call in msg.tool_calls:
            res = sql_tools.execute(call.function.name, call.function.arguments, user)
            used.append(f"{call.function.name}({call.function.arguments})")
            results.append(res)
            msgs.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(res)})
    return "Sorry, I could not complete the lookup.", results, used


def answer(question, user):
    route = route_question(question)
    sources, used = [], []
    if route == "policy":
        text, sources = rag.policy_answer(question, user["role"])
    elif route == "data":
        text, results, used = run_data(question, user)
        sources = ["HR database"] if used else []
    else:
        chunks = rag.relevant(question, user["role"])
        _, results, used = run_data(question, user)
        context = "\n\n".join(f"[{c['source']} p{c['page']}] {c['text']}" for c in chunks) or "(none)"
        prompt = rag.load_prompt("mixed", question=question, context=context, data=json.dumps(results))
        text = (rag.chat([{"role": "user", "content": prompt}]).content or "").strip()
        sources = sorted({f"{c['source']} p{c['page']}" for c in chunks}) + (["HR database"] if used else [])
    return {"route": route, "answer": text, "sources": sources, "tools": used}