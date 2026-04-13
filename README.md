# Crypto ETL Pipeline

A minimal end-to-end ETL pipeline that extracts crypto market data from the [CoinGecko API](https://www.coingecko.com/en/api), loads it into PostgreSQL, and transforms it with pure SQL.

```
CoinGecko API ──→ Python (extract) ──→ PostgreSQL (raw) ──→ SQL (transform) ──→ coin_analytics
```

## What it does

1. **Extract** — Fetches top N coins by market cap from CoinGecko (with CSV fallback).
2. **Load** — Inserts raw data into a `raw_market_data` table.
3. **Transform** — SQL computes: market cap rank, dominance %, volume/mcap ratio, volatility flag.
4. **Verify** — Prints the top 10 coins to confirm everything worked.

## Tech stack

- Python 3.12
- PostgreSQL 16
- Docker & Docker Compose
- SQL for transformations (no pandas)

## Quick start

```bash
# 1. Clone
git clone https://github.com/<your-username>/crypto-etl-pipeline.git
cd crypto-etl-pipeline

# 2. Create your .env
cp .env.example .env

# 3. Run
docker compose up --build
```

That's it. The pipeline runs once, prints results, and exits. The database stays running so you can query it:

```bash
docker exec -it crypto_db psql -U etl_user -d crypto

-- Check the analytics table
SELECT symbol, current_price, market_cap_rank, market_dominance_pct, volatility_flag
FROM coin_analytics
ORDER BY market_cap_rank
LIMIT 10;
```

## Project structure

```
├── docker-compose.yml      # PostgreSQL + ETL containers
├── Dockerfile
├── requirements.txt
├── .env.example
├── sql/
│   ├── init.sql            # Raw + analytics table schemas
│   └── transform.sql       # SQL transformations
└── src/
    ├── extract.py          # API fetch + CSV fallback
    ├── load.py             # Batch insert into PostgreSQL
    └── pipeline.py         # Orchestrator
```

## SQL transformations

The transform step (`sql/transform.sql`) computes these columns from the raw data:

| Column | What it is |
|---|---|
| `market_cap_rank` | Rank by market cap using `RANK() OVER` |
| `market_dominance_pct` | Coin's share of total market cap |
| `volume_to_mcap_ratio` | Trading volume relative to market cap (liquidity signal) |
| `volatility_flag` | `HIGH` (>10%), `MEDIUM` (>5%), `LOW` based on 24h price change |

## Run it again

The pipeline appends a new batch each run, so you can schedule it (cron, Airflow, etc.) to build a history:

```bash
docker compose run etl
```

## License

MIT
