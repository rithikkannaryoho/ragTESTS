from celery.result import AsyncResult
from fastapi import FastAPI

from celery_app import celery_app

app = FastAPI(title="Ingestion API")


@app.post("/ingest", status_code=202)
def ingest(reset: bool = False):
    """Queues the job and returns at once with a task id."""
    task = celery_app.send_task("ingest_tasks.run_ingest", kwargs={"folder": "docs", "reset": reset})
    return {"task_id": task.id}


@app.get("/ingest/{task_id}")
def status(task_id: str):
    r = AsyncResult(task_id, app=celery_app)
    if r.state == "SUCCESS":
        return {"task_id": task_id, "status": "SUCCESS", "result": r.result}
    if r.state == "FAILURE":
        return {"task_id": task_id, "status": "FAILURE", "error": str(r.result)}
    return {"task_id": task_id, "status": r.state}