import logging
import os
import sys
from pathlib import Path

import psycopg
from dotenv import load_dotenv

from extract import extract
from load import load

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
TOP_N = int(os.getenv("TOP_N_COINS", 50))
TRANSFORM_SQL = Path(__file__).resolve().parent.parent / "sql" / "transform.sql"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def run_transform(database_url: str):
    """Execute the SQL transformation script."""
    sql = TRANSFORM_SQL.read_text()

    conn = psycopg.connect(database_url)
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
        conn.commit()
        logger.info("SQL transformations applied.")
    finally:
        conn.close()


def verify(database_url: str):
    """Print top 10 coins from analytics as a sanity check."""
    conn = psycopg.connect(database_url)
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT symbol, current_price, market_cap_rank,
                       market_dominance_pct, volatility_flag
                FROM coin_analytics
                ORDER BY market_cap_rank
                LIMIT 10
            """)
            rows = cur.fetchall()
    finally:
        conn.close()

    logger.info("── Top 10 coins ──")
    header = f"  {'Symbol':<8} {'Price':>12} {'Rank':>6} {'Dominance':>10} {'Volatility':>10}"
    logger.info(header)

    for symbol, price, rank, dominance, vol_flag in rows:
        logger.info(
            "  %-8s %12.2f %6d %9.2f%% %10s",
            symbol.upper(), float(price), rank, float(dominance), vol_flag,
        )


def main():
    if not DATABASE_URL:
        logger.error("DATABASE_URL is not set. Copy .env.example → .env")
        sys.exit(1)

    logger.info("Starting ETL pipeline (top %d coins)...", TOP_N)

    # 1. Extract
    records = extract(top_n=TOP_N)
    if not records:
        logger.error("No data extracted. Stopping.")
        sys.exit(1)

    # 2. Load
    loaded = load(records, DATABASE_URL)
    logger.info("Loaded %d records into raw table.", loaded)

    # 3. Transform
    run_transform(DATABASE_URL)

    # 4. Verify
    verify(DATABASE_URL)

    logger.info("Pipeline finished successfully.")


if __name__ == "__main__":
    main()