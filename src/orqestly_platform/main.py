import uvicorn
from fastapi import FastAPI

from orqestly_platform.api.routes import router
from orqestly_platform.config import get_settings
from orqestly_platform.logging import configure_logging

settings = get_settings()
configure_logging(settings.log_level)

app = FastAPI(title="Orqestly Platform", version="0.1.0")
app.include_router(router)


def run() -> None:
    uvicorn.run(
        "orqestly_platform.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=False,
    )


if __name__ == "__main__":
    run()
