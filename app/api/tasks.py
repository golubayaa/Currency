import asyncio
from typing import List, Optional

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.services.background import background_task
from app.nats.client import nats_client
from app.schemas import HealthResponse, FetchRecordRead
from app.crud import get_fetch_records, get_last_fetch_record, get_last_fetch_record


router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/run", summary="Вызов фоновой задачи")
async def run_task(session: AsyncSession = Depends(get_session)):
    """Запускает фоновую задачу 1 раз сразу же"""
    asyncio.create_task(background_task.run_once())
    return {"status": "started"}


@router.get("/fetch-records", response_model=List[FetchRecordRead], summary="Список выполненных фоновых задач")
async def list_fetch_records(session: AsyncSession = Depends(get_session)):
    """Возвращает список всех записей о получениях данных из внешнего API"""
    return await get_fetch_records(session)


@router.get("/health", response_model=HealthResponse, summary="health check")
async def health(session: AsyncSession = Depends(get_session)):
    """Возвращает health info: соединение NATS, фоновую задачу, и последнюю запись о получении данных"""
    last = await get_last_fetch_record(session)
    nats_connected = False
    try:
        nats_connected = bool(nats_client.nc and getattr(nats_client.nc, 'is_connected', False))
    except Exception:
        nats_connected = False
    background_running = bool(background_task._task and not background_task._task.done())
    last_err = None
    if last and isinstance(last.payload, dict) and last.payload.get("error"):
        last_err = str(last.payload.get("error"))

    return {
        "nats_connected": nats_connected,
        "background_running": background_running,
        "last_fetch": last,
        "last_fetch_error": last_err,
    }
