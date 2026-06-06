from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./crimespot.db"
    secret_key: str = "dev-secret-key"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    ml_model_path: str = "models/hotspot_model.joblib"

    class Config:
        env_file = ".env"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
