import logging
from typing import Any, Dict, List

from psycopg2.extras import execute_values

from config.settings import get_settings
from scripts.db import ensure_products_table, get_connection
from scripts.utils import configure_logging, read_json, to_decimal_2dp


logger = logging.getLogger(__name__)


def _parse_record(record: Dict[str, Any]) -> Dict[str, Any]:
    # Cast types defensively; schema constraints will guard the rest.
    return {
        "id": int(record["id"]),
        "title": str(record["title"]).strip(),
        "price": to_decimal_2dp(record["price"]),
        "category": str(record["category"]).strip() if record.get("category") is not None else None,
        "description": record.get("description"),
    }


def load_products(input_path: str) -> str:
    """
    Load task entrypoint.
    - Create the target table if it does not exist
    - Upsert records using `ON CONFLICT (id)` to keep inserts idempotent
    """

    configure_logging()
    settings = get_settings()

    payload = read_json(input_path)
    if not isinstance(payload, list):
        raise ValueError(f"Expected list payload in transformed file but got: {type(payload)}")

    logger.info("Loading transformed products from: %s", input_path)
    records_in = payload
    if not records_in:
        logger.warning("No records to load (empty transformed payload).")
        return input_path

    ensure_products_table(settings.db_schema, settings.target_table)

    rows = [_parse_record(r) for r in records_in]
    insert_sql = f"""
        INSERT INTO {settings.db_schema}.{settings.target_table}
          (id, title, price, category, description)
        VALUES %s
        ON CONFLICT (id) DO UPDATE SET
          title = EXCLUDED.title,
          price = EXCLUDED.price,
          category = EXCLUDED.category,
          description = EXCLUDED.description;
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            # execute_values is much faster than inserting one row at a time.
            values: List[tuple] = [
                (
                    row["id"],
                    row["title"],
                    row["price"],  # psycopg2 handles Decimal -> numeric
                    row["category"],
                    row["description"],
                )
                for row in rows
            ]
            execute_values(cur, insert_sql, values, page_size=1000)

    logger.info("Load complete. Upserted %s products.", len(rows))
    return input_path


if __name__ == "__main__":
    import sys

    inp = sys.argv[1] if len(sys.argv) > 1 else "/tmp/products_transformed.json"
    load_products(inp)

