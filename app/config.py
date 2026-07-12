from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = ""

    META_APP_ID: str = ""
    META_APP_SECRET: str = ""
    META_REDIRECT_URI: str = ""
    GRAPH_API_VERSION: str = "v19.0"

    ANTHROPIC_API_KEY: str = ""
    IMAGE_PROVIDER: str = "openai"
    OPENAI_API_KEY: str = ""
    STABILITY_API_KEY: str = ""

    SHEET_POLL_INTERVAL_SECONDS: int = 60
    REDIS_URL: str = "redis://localhost:6379/0"

    ENV: str = "development"
    FRONTEND_URL: str = "http://localhost:3000"

    class Config:
        env_file = ".env"


settings = Settings()
