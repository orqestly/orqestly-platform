from celery import Celery  # type: ignore[import-untyped]

from orqestly_platform.config import get_settings

settings = get_settings()

celery_app = Celery(
    "orqestly_worker",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
)
