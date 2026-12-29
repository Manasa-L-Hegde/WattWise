from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "WattWise API"
    ENVIRONMENT: str = "development"
    MONGODB_URI: str = ""
    MONGODB_DATABASE: str = "wattwise"
    JWT_SECRET_KEY: str = "local-development-secret-change-this"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:4173"
    ML_SERVICE_URL: str = ""
    GENAI_SERVICE_URL: str = ""
    ETL_SERVICE_URL: str = ""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origins(self):
        return [x.strip() for x in self.CORS_ORIGINS.split(",") if x.strip()]

settings = Settings()
