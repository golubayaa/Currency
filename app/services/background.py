import asyncio
import logging
from typing import Optional

import httpx

from app.config import settings
from app.db import AsyncSessionLocal
from app.crud import create_fetch_record, create_currency, delete_currencies_except
from app.nats.client import nats_client
from app.ws.manager import manager

logger = logging.getLogger(__name__)


class BackgroundTask:
    def __init__(self):
        self._task: Optional[asyncio.Task] = None
        self._stop = asyncio.Event()
        self.interval = settings.BACKGROUND_INTERVAL

    async def _loop(self):
        """Фоновый цикл"""
        while not self._stop.is_set():
            await self._run_once_internal()
            await asyncio.wait([self._stop.wait()], timeout=self.interval)

    async def _run_once_internal(self):
        payload = None
        try:
            async with httpx.AsyncClient() as client:
                r = await client.get(settings.EXTERNAL_API_URL, timeout=20.0)
                r.raise_for_status()
                payload = r.json()
        except httpx.RequestError as exc:
            # Сохраняем запись с ошибкой
            if payload is None:
                async with AsyncSessionLocal() as session:
                    fr = await create_fetch_record(session, source=settings.EXTERNAL_API_URL, payload={"error": str(exc)})
                    out = {"event": "fetch_failed", "record": {"id": fr.id, "source": fr.source, "error": str(exc)}}
                    await nats_client.publish("items.updates", out)
                    await manager.broadcast(out)
                return
            
        # Сохранение данных в БД
        async with AsyncSessionLocal() as session:
            fr = await create_fetch_record(session, source=settings.EXTERNAL_API_URL, payload=payload)
            await delete_currencies_except(session, fr.id)
            valutes = payload.get("Valute") or {}
            for code, v in valutes.items():
                await create_currency(session, fr.id, code, v)
            out = {"event": "fetch", "record": {"id": fr.id, "source": fr.source}}
            await nats_client.publish("items.updates", out)
            await manager.broadcast(out)


    async def run_once(self):
        # Публичная функция для  принудительного запуска задачи 1 раз
        await self._run_once_internal()

    async def start(self):
        if self._task and not self._task.done():
            return
        self._stop.clear()
        self._task = asyncio.create_task(self._loop())

    async def stop(self):
        self._stop.set()
        if self._task:
            await self._task


background_task = BackgroundTask()
