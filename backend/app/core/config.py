from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    SIGNUP_SECRET: str
    # Optional live-demo account, seeded idempotently when set (see README)
    DB_SCHEMA: str = ""  # optional Postgres schema (shared Neon DB)
    DEMO_USERNAME: str = "demo"
    DEMO_EMAIL: str = "demo@cortexflow.example"
    DEMO_PASSWORD: str = ""

    class Config:
        env_file = ".env"

settings = Settings()
