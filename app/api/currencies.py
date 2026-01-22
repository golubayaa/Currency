from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.nats.client import nats_client
from app.ws.manager import manager
from app.db import get_session
from app.schemas import CurrencyCreate, CurrencyRead, CurrencyUpdate
from app.crud import create_item, delete_item, get_item, get_latest_currency_by_code, get_currencies, update_item

router = APIRouter(prefix="/currencies", tags=["currencies"])


@router.get("/", response_model=List[CurrencyRead], summary="Список всех последних записей валют")
async def list_currencies(fetch_id: Optional[int] = None, session: AsyncSession = Depends(get_session)):
    if fetch_id is None:
        return await get_currencies(session)
    return await get_currencies(session, fetch_id=fetch_id)


@router.get("/{char_code}", response_model=CurrencyRead, summary="Последняя  запись валюты по ее буквенному коду")
async def get_currency(char_code: str, session: AsyncSession = Depends(get_session)):
    cur = await get_latest_currency_by_code(session, char_code.upper())
    if not cur:
        raise HTTPException(status_code=404, detail="Currency not found")
    return cur


@router.get("/by-id/{id}", response_model=CurrencyRead, summary="Получить валюту по id")
async def get_currency_by_id(id: int, session: AsyncSession = Depends(get_session)):
    db_item = await get_item(session, id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Currency not found")
    return db_item


@router.post("/", response_model=CurrencyRead, summary="Ввести валюту вручную")
async def create_currency(item: CurrencyCreate, session: AsyncSession = Depends(get_session)):
    db_item = await create_item(session, item)
    payload = {"event": "created", "item": CurrencyRead.model_validate(db_item).model_dump()}
    await nats_client.publish("items.updates", payload)
    await manager.broadcast(payload)
    return db_item


@router.put("/{id}", response_model=CurrencyRead, summary="Обновить данные валюты по id")
async def put_currency(id: int, payload: CurrencyUpdate, session: AsyncSession = Depends(get_session)):
    db_item = await get_item(session, id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    updated = await update_item(session, id, payload.model_dump(exclude_none=True))
    payload = {"event": "updated", "item": CurrencyRead.model_validate(updated).model_dump()}
    await nats_client.publish("items.updates", payload)
    await manager.broadcast(payload)
    return updated


@router.delete("/{id}", summary="Удалить валюту по id")
async def remove_currency(id: int, session: AsyncSession = Depends(get_session)):
    db_item = await get_item(session, id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    await delete_item(session, id)
    payload = {"event": "deleted", "item_id": id}
    await nats_client.publish("items.updates", payload)
    await manager.broadcast(payload)
    return {"status": "ok"}