import json
import logging


from nats.aio.client import Client as NATS

from app.config import settings

logger = logging.getLogger(__name__)


class NatsClient:
    def __init__(self):
        self.nc: NATS | None = None
        self._subs = []

    async def connect(self):
        self.nc = NATS()
        await self.nc.connect(servers=[settings.NATS_URL])
        # подпись на обновления предметов
        await self.nc.subscribe("items.updates", cb=self._on_message)

    async def _on_message(self, msg):
        # При в nats о обносвлении рассылаем по ws информацию об этом
        data = json.loads(msg.data.decode())
        logger.info(f"\n---------------------------------------------------------------\nполучение сообщения в nats: {msg.subject}, данные: {data}\n---------------------------------------------------------------\n")

    async def publish(self, subject: str, message: dict):
        if not self.nc or not self.nc.is_connected:
            return
        await self.nc.publish(subject, json.dumps(message, default=str).encode())

    async def close(self):
        if self.nc and self.nc.is_connected:
            await self.nc.drain()
            await self.nc.close()


nats_client = NatsClient()
