from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "TrackFlow API"

    DATABASE_URL: str

    MONGODB_URL: str
    MONGODB_DB: str = "TrackFlow"

    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_MINUTES: int = 60

    FRONTEND_ORIGIN: str = "http://localhost:5173"

    TEST_CUSTOMER_EMAIL: str = ""    
    TEST_CUSTOMER_PASSWORD: str = ""    

    TEST_PARTNER_EMAIL: str = ""
    TEST_PARTNER_PASSWORD: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()