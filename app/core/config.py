from pydantic_settings import BaseSettings, SettingsConfigDict


# loads all settings from the env file
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "FinBank DBMS"
    DEBUG: bool = False
    DATABASE_URL: str
    LOG_LEVEL: str = "INFO"


# single settings object for the whole app
settings = Settings()
