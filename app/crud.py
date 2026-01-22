from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas import CurrencyCreate
from app.models import Currency, FetchRecord


async def get_item(session: AsyncSession, item_id: int):
    q = await session.execute(select(Currency).where(Currency.id == item_id))
    return q.scalars().first()


async def create_item(session: AsyncSession, item: CurrencyCreate):
    db_item = Currency(
name=item.name, 
valute_id=item.valute_id,
num_code=item.num_code,
char_code=item.char_code,
nominal=item.nominal,
previous=item.previous,
value=item.value)
    session.add(db_item)
    await session.commit()
    await session.refresh(db_item)
    return db_item


async def update_item(session: AsyncSession, item_id: int, payload: dict):
    await session.execute(update(Currency).where(Currency.id == item_id).values(**payload))
    await session.commit()
    return await get_item(session, item_id)


async def delete_item(session: AsyncSession, item_id: int):
    await session.execute(delete(Currency).where(Currency.id == item_id))
    await session.commit()
    return True


async def create_fetch_record(session: AsyncSession, source: str, payload: dict):
    fr = FetchRecord(source=source, payload=payload)
    session.add(fr)
    await session.commit()
    await session.refresh(fr)
    return fr


async def get_fetch_records(session: AsyncSession):
    q = await session.execute(select(FetchRecord).order_by(FetchRecord.fetched_at.desc()))
    return q.scalars().all()


async def get_last_fetch_record(session: AsyncSession):
    q = await session.execute(select(FetchRecord).order_by(FetchRecord.fetched_at.desc()).limit(1))
    return q.scalars().first()


async def create_currency(session: AsyncSession, fetch_id: int, char_code: str, data: dict):
    valute_id = data.get("ID")
    num_code = data.get("NumCode")
    nominal = int(data.get("Nominal", 1))
    name = data.get("Name")
    value = float(data.get("Value"))
    previous = data.get("Previous")
    if previous is not None:
        previous = float(previous)

    cur = Currency(
        fetch_id=fetch_id,
        valute_id=valute_id,
        num_code=num_code,
        char_code=char_code,
        nominal=nominal,
        name=name,
        value=value,
        previous=previous,
    )
    session.add(cur)
    await session.commit()
    await session.refresh(cur)
    return cur


async def get_currencies(session: AsyncSession, fetch_id: int = None):
    stmt = select(Currency)
    if fetch_id is not None:
        stmt = stmt.where(Currency.fetch_id == fetch_id)
    stmt = stmt.order_by(Currency.char_code)
    q = await session.execute(stmt)
    return q.scalars().all()


async def get_latest_currency_by_code(session: AsyncSession, char_code: str):
    sub = select(FetchRecord.id).order_by(FetchRecord.fetched_at.desc()).limit(1)
    stmt = select(Currency).where(Currency.char_code == char_code).limit(1)
    q = await session.execute(stmt)
    return q.scalars().first()


async def delete_currencies_except(session: AsyncSession, keep_fetch_id: int):
    await session.execute(delete(Currency).where(Currency.fetch_id != keep_fetch_id))
    await session.commit()
