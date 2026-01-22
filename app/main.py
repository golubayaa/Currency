import os
import sys
import logging

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db import engine, Base
from app.api import currencies, tasks
from app.ws import router as ws_router
from app.nats.client import nats_client
from app.services.background import background_task

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Currencies",
    version="0.1.0",
    openapi_url="/openapi.json",
    docs_url="/docs",
    openapi_tags=[
    {"name": "currencies", "description": "Операции с валютами"},
    {"name": "tasks", "description": "Фоновая задача"}
],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(currencies.router)
app.include_router(tasks.router)
app.include_router(ws_router.router)


@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    try:
        await nats_client.connect()
    except Exception as e:
        logger.warning("Failed to connect to NATS: %s", e)
    await background_task.start()


@app.on_event("shutdown")
async def on_shutdown():
    await background_task.stop()
    try:
        await nats_client.close()
    except Exception:
        pass


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
