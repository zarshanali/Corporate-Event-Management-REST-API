# Import settings management tools.
from pydantic_settings import BaseSettings, SettingsConfigDict


# Load application settings from the .env file.
class Settings(BaseSettings):

    DATABASE_URL: str

    SECRET_KEY: str

    ALGORITHM: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


# Create one settings object for the application.
settings = Settings()