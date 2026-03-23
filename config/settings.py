import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    api_url: str
    data_dir: str

    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str

    db_schema: str
    target_table: str


def get_settings() -> Settings:
    """
    Centralized configuration reader so ETL scripts and Airflow share the same env contract.

    Note: In this Dockerized setup, `docker-compose` provides environment variables via `env_file`.
    """

    db_host = os.getenv("POSTGRES_HOST", "postgres")
    env_port = int(os.getenv("POSTGRES_PORT", "5432"))
    # Docker internal service-to-service traffic should target container port 5432.
    db_port = 5432 if db_host == "postgres" else env_port

    return Settings(
        api_url=os.getenv("API_URL", "https://fakestoreapi.com/products"),
        data_dir=os.getenv("DATA_DIR", "/opt/airflow/data"),
        db_host=db_host,
        db_port=db_port,
        db_name=os.getenv("POSTGRES_DB", "ecommerce"),
        db_user=os.getenv("POSTGRES_USER", "jyothish"),
        db_password=os.getenv("POSTGRES_PASSWORD", "jyothish"),
        db_schema=os.getenv("DB_SCHEMA", "public"),
        target_table=os.getenv("TARGET_TABLE", "products"),
    )

