import os
from datetime import timedelta


class Settings:
	# App
	APP_NAME: str = os.getenv("APP_NAME", "Fintech API")
	API_PREFIX: str = "/api"
	DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"

	# Database
	SQLITE_DB_PATH: str = os.getenv("SQLITE_DB_PATH", "./fintech.db")
	SQLALCHEMY_DATABASE_URI: str = f"sqlite:///{SQLITE_DB_PATH}"

	# Security
	JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "change-this-in-production")
	JWT_ALGORITHM: str = "HS256"
	ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
	ACCESS_TOKEN_EXPIRE_DELTA: timedelta = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

	# Rate limiting
	RATE_LIMIT_WINDOW_SECONDS: int = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60"))
	RATE_LIMIT_MAX_REQUESTS: int = int(os.getenv("RATE_LIMIT_MAX_REQUESTS", "20"))


settings = Settings()


