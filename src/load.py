import logging

import psycopg2
from psycopg2.extras import execute_values

logger = logging.getLogger(__name__)

INSERT_SQL = """
    INSERT INTO raw_market_data
        (coin_id, symbol, name, current_price, market_cap,
         total_volume, price_change_pct_24h, circulating_supply)
    VALUES %s
"""


def get_connection(database_url: str):
    """Open a connection to PostgreSQL."""
    return psycopg2.connect(database_url)


def load(records: list[dict], database_url: str) -> int:
    """Insert a batch of coin records. Returns row count."""

    if not records:
        logger.warning("Nothing to load — records list is empty.")
        return 0

    rows = [
        (
            r["coin_id"],
            r["symbol"],
            r["name"],
            r["current_price"],
            r["market_cap"],
            r["total_volume"],
            r.get("price_change_pct_24h"),
            r.get("circulating_supply"),
        )
        for r in records
    ]

    conn = get_connection(database_url)
    try:
        with conn.cursor() as cur:
            execute_values(cur, INSERT_SQL, rows)
        conn.commit()
        logger.info("Loaded %d rows into raw_market_data.", len(rows))
        return len(rows)
    finally:
        conn.close()