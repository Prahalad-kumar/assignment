import os

class Settings:
    DATABASE_URL = os.getenv("DATABASE_URL")
    FLASK_BASE_URL = os.getenv("FLASK_BASE_URL")

settings = Settings()