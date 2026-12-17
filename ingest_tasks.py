import openai

from celery_app import celery_app
from ingest import ingest_folder


@celery_app.task(bind=True, autoretry_for=(openai.APIConnectionError, openai.APITimeoutError, openai.RateLimitError),
                 retry_backoff=2, retry_kwargs={"max_retries": 3})
def run_ingest(self, folder="docs", reset=False):
    return ingest_folder(folder, reset)