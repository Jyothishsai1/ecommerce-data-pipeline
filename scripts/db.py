import logging
import os
from contextlib import contextmanager
from typing import Generator, Optional

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

from config.settings import get_settings


logger = logging.getLogger(__name__)


def _build_conn_str() -> str:
    s = get_settings()
    return f"host={s.db_host} port={s.db_port} dbname={s.db_name} user={s.db_user} password={s.db_password}"


@contextmanager
def get_connection() -> Generator[psycopg2.extensions.connection, None, None]:
    """
    Connection helper for ETL scripts.
    """

    conn = psycopg2.connect(_build_conn_str())
    # ETL scripts typically run short-lived jobs; AUTOCOMMIT keeps the load task simple.
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    try:
        yield conn
    finally:
        conn.close()


def ensure_products_table(schema: str, table: str) -> None:
    """
    Create the target table if it does not exist.
    """

    ddl = f"""
    CREATE TABLE IF NOT EXISTS {schema}.{table} (
      id INTEGER PRIMARY KEY,
      title TEXT NOT NULL,
      price NUMERIC(10,2) NOT NULL,
      category TEXT,
      description TEXT
    );
    """

    with get_connection() as conn:
        # DDL is short; AUTOCOMMIT avoids accidental long transactions.
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        with conn.cursor() as cur:
            logger.info("Ensuring target table exists: %s.%s", schema, table)
            cur.execute(ddl)

