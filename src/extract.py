import csv
import logging
import os
from pathlib import Path

import requests

logger = logging.getLogger(__name__)

COINGECKO_URL = "https://api.coingecko.com/api/v3/coins/markets"
FALLBACK_CSV = Path(__file__).resolve().parent.parent / "data" / "sample_market_data.csv"


def fetch_from_api(top_n: int = 50) -> list[dict]:
    """Fetch the top N coins by market cap from CoinGecko."""

    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": top_n,
        "page": 1,
        "sparkline": "false",
    }

    response = requests.get(COINGECKO_URL, params=params, timeout=30)
    response.raise_for_status()

    raw = response.json()
    logger.info("Fetched %d coins from CoinGecko API.", len(raw))

    return [
        {
            "coin_id": coin["id"],
            "symbol": coin["symbol"],
            "name": coin["name"],
            "current_price": coin["current_price"],
            "market_cap": coin["market_cap"],
            "total_volume": coin["total_volume"],
            "price_change_pct_24h": coin.get("price_change_percentage_24h"),
            "circulating_supply": coin.get("circulating_supply"),
        }
        for coin in raw
    ]


def fetch_from_csv() -> list[dict]:
    """Load market data from a local CSV (fallback / demo mode)."""

    if not FALLBACK_CSV.exists():
        logger.warning("No fallback CSV found at %s", FALLBACK_CSV)
        return []

    with open(FALLBACK_CSV, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    logger.info("Loaded %d rows from fallback CSV.", len(rows))
    return rows


def extract(top_n: int = 50) -> list[dict]:
    """Try API first, fall back to CSV if anything goes wrong."""
    try:
        return fetch_from_api(top_n)
    except requests.RequestException as err:
        logger.warning("API call failed (%s). Falling back to CSV.", err)
        return fetch_from_csv()