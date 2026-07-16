"""Celery App Configuration"""
from celery import Celery

celery_app = Celery("aria", broker="redis://localhost:6379/0", backend="redis://localhost:6379/0")
