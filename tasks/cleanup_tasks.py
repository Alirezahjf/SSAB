"""Cleanup Tasks"""
from .celery_app import celery_app

@celery_app.task
def cleanup_old_data():
    return {"status": "cleaned"}
