CREATE TABLE IF NOT EXISTS raw_market_data (
    id            SERIAL PRIMARY KEY,
    coin_id       VARCHAR(100)   NOT NULL,
    symbol        VARCHAR(20)    NOT NULL,
    name          VARCHAR(100)   NOT NULL,
    current_price NUMERIC(20,8),
    market_cap    BIGINT,
    total_volume  BIGINT,
    price_change_pct_24h  NUMERIC(10,4),
    circulating_supply    NUMERIC(20,2),
    fetched_at    TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS coin_analytics (
    id            SERIAL PRIMARY KEY,
    coin_id       VARCHAR(100)   NOT NULL,
    symbol        VARCHAR(20)    NOT NULL,
    name          VARCHAR(100)   NOT NULL,
    current_price NUMERIC(20,8),
    market_cap    BIGINT,
    total_volume  BIGINT,
    price_change_pct_24h  NUMERIC(10,4),
    market_cap_rank       INT,
    market_dominance_pct  NUMERIC(10,4),
    volume_to_mcap_ratio  NUMERIC(10,6),
    volatility_flag       VARCHAR(10),
    computed_at   TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_analytics_symbol ON coin_analytics (symbol);
CREATE INDEX IF NOT EXISTS idx_raw_fetched_at   ON raw_market_data (fetched_at);