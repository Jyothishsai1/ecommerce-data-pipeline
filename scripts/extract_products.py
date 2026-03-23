import json
import logging
from pathlib import Path
from typing import Any, List, Optional

import requests

from config.settings import get_settings
from scripts.utils import configure_logging, ensure_dir, write_json


logger = logging.getLogger(__name__)


def fetch_products(api_url: str, timeout_s: int = 30) -> List[dict]:
    """
    Extract: fetch raw product records from the public API.
    """

    logger.info("Extracting products from API: %s", api_url)
    resp = requests.get(api_url, timeout=timeout_s)
    resp.raise_for_status()

    payload: Any = resp.json()
    if not isinstance(payload, list):
        raise ValueError(f"Expected a JSON list from API but got: {type(payload)}")
    return payload  # type: ignore[return-value]


def extract_products(output_path: str, api_url: Optional[str] = None) -> str:
    """
    Extract task entrypoint.
    Saves raw API payload to a file for downstream transform/load stages.
    """

    configure_logging()
    settings = get_settings()
    api_url = api_url or settings.api_url

    raw = fetch_products(api_url=api_url)
    ensure_dir(str(Path(output_path).parent))
    write_json(output_path, raw)

    # Log a small sample so failures are easier to debug.
    if raw:
        logger.info("Extracted %s products. Sample: %s", len(raw), json.dumps({k: raw[0].get(k) for k in ["id", "title", "price"]}))
    else:
        logger.warning("API returned an empty product list.")

    return output_path


if __name__ == "__main__":
    # Minimal local-run helper:
    #   python scripts/extract_products.py /tmp/products_raw.json
    import sys

    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/products_raw.json"
    extract_products(out)

