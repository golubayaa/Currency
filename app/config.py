from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:////data/currency.db"
    NATS_URL: str = "nats://127.0.0.1:4222"
    BACKGROUND_INTERVAL: int = 60*60
    EXTERNAL_API_URL: str = "https://www.cbr-xml-daily.ru/daily_json.js"
    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()

if __name__ == "__main__":
    import json
    try:
        data = settings.model_dump()
    except AttributeError:
        data = settings.model_dump()
    print(json.dumps(data, indent=2, default=str))
