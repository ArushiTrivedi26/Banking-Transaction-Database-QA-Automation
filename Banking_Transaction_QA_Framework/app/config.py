from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: str = "local"
    secret_key: str = "local-only-change-this-secret"
    access_token_expire_minutes: int = 60
    database_url: str = "sqlite:///./banking_qa.db"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
