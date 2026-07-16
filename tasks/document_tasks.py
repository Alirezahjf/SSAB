"""Document Processing Tasks"""
from .celery_app import celery_app

@celery_app.task
def process_document(file_path: str):
    return {"status": "processed", "path": file_path}
