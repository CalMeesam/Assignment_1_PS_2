from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    POLL_INTERVAL_SECONDS: int = 5
    APP_ENV: str = "development"

    class Config:
        env_file = ".env"


settings = Settings()
