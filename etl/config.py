import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    postgres_host: str = os.getenv("POSTGRES_HOST", "postgres")
    postgres_port: int = int(os.getenv("POSTGRES_PORT", "5432"))
    postgres_user: str = os.getenv("POSTGRES_USER", "etl_user")
    postgres_password: str = os.getenv("POSTGRES_PASSWORD", "etl_pass")
    postgres_db: str = os.getenv("POSTGRES_DB", "etl_db")
    redis_host: str = os.getenv("REDIS_HOST", "redis")
    redis_port: int = int(os.getenv("REDIS_PORT", "6379"))
    scrape_urls: tuple[str, ...] = tuple(
        u.strip() for u in os.getenv("SCRAPE_URLS", "https://quotes.toscrape.com/").split(",") if u.strip()
    )
    scrape_max_pages: int = int(os.getenv("SCRAPE_MAX_PAGES", "3"))
    scrape_proxies: tuple[str, ...] = tuple(u.strip() for u in os.getenv("SCRAPE_PROXIES", "").split(",") if u.strip())
    etl_batch_size: int = int(os.getenv("ETL_BATCH_SIZE", "200"))


SETTINGS = Settings()
