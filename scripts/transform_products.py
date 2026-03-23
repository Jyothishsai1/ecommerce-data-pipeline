import logging
from decimal import Decimal
from typing import Any, Dict, List

import pandas as pd

from scripts.utils import configure_logging, read_json, to_decimal_2dp, write_json


logger = logging.getLogger(__name__)


def transform_products(input_path: str, output_path: str) -> str:
    """
    Transform task entrypoint.
    - Remove nulls (for required fields)
    - Normalize strings (trim/lowercase)
    - Format price as 2-decimal Decimal
    - Keep only portfolio-friendly target columns
    """

    configure_logging()

    raw = read_json(input_path)
    if not isinstance(raw, list):
        raise ValueError(f"Expected list payload in raw file but got: {type(raw)}")

    logger.info("Transforming payload from: %s", input_path)
    df = pd.DataFrame(raw)

    required = ["id", "title", "price", "category", "description"]
    df = df.dropna(subset=required)

    # Normalize string fields
    df["title"] = df["title"].astype(str).str.strip()
    df["category"] = df["category"].astype(str).str.strip().str.lower()

    # Normalize description
    df["description"] = df["description"].astype(str).str.strip()

    # Format price to 2dp Decimal (stored as string for JSON transport)
    df["price"] = df["price"].apply(lambda x: to_decimal_2dp(x))
    df["price"] = df["price"].apply(lambda d: str(d) if isinstance(d, Decimal) else str(d))

    out_cols = [
        "id",
        "title",
        "price",
        "category",
        "description",
    ]
    df_out = df[out_cols].copy()

    records: List[Dict[str, Any]] = df_out.to_dict(orient="records")
    write_json(output_path, records)

    logger.info("Transform complete. Rows out: %s", len(records))
    if records:
        sample = {k: records[0].get(k) for k in ["id", "title", "price", "category"]}
        logger.info("Sample transformed record: %s", sample)

    return output_path


if __name__ == "__main__":
    import sys

    inp = sys.argv[1] if len(sys.argv) > 1 else "/tmp/products_raw.json"
    out = sys.argv[2] if len(sys.argv) > 2 else "/tmp/products_transformed.json"
    transform_products(inp, out)

