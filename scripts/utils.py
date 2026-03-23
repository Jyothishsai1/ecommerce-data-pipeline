import json
import logging
import os
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Dict


def configure_logging() -> None:
    """
    Keep logging consistent across Airflow tasks and local runs.
    Airflow already configures handlers, so this mostly sets levels/format.
    """

    root = logging.getLogger()
    if root.handlers:
        root.setLevel(os.getenv("LOG_LEVEL", "INFO"))
        return

    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def to_decimal_2dp(value: Any) -> Decimal:
    """
    Convert a price-like value to a Decimal with 2 decimal places.
    """

    # Decimal(str(x)) avoids common float binary rounding issues.
    d = Decimal(str(value))
    return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def read_json(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: str, payload: Any) -> None:
    parent = os.path.dirname(path)
    if parent:
        ensure_dir(parent)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2, default=str)


def summarize_record(record: Dict[str, Any], max_len: int = 120) -> str:
    """
    Lightweight structured log helper.
    """

    s = json.dumps({k: record.get(k) for k in record.keys() if k in {"id", "title", "price", "category"}}, ensure_ascii=False)
    return s[:max_len] + ("..." if len(s) > max_len else "")

