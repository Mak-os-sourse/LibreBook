import os

from dotenv import load_dotenv

load_dotenv("settings.env")


def env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Settings:
    jwt_key: str = os.getenv("JWT_KEY", "")
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
    jwt_refresh_exp: int = int(os.getenv("JWT_REFRESH_EXP", 2592000))
    jwt_access_exp: int = int(os.getenv("JWT_ACCESS_EXP", 900))
    jwt_cookie_secure: bool = env_bool("JWT_COOKIE_SECURE", False)

    db_host: str | None = os.getenv("DB_HOST")
    db_user: str | None = os.getenv("DB_USER")
    db_password: str | None = os.getenv("DB_PASSWORD")
    db_name: str | None = os.getenv("DB_DB_NAME")


settings = Settings()
