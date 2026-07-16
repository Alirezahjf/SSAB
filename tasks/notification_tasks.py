"""Notification Tasks"""
from .celery_app import celery_app

@celery_app.task
def send_notification(user_id: int, message: str):
    return {"status": "sent", "user_id": user_id}
