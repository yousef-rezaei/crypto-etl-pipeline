TRUNCATE TABLE coin_analytics;

INSERT INTO coin_analytics (
    coin_id, symbol, name,
    current_price, market_cap, total_volume,
    price_change_pct_24h,
    market_cap_rank,
    market_dominance_pct,
    volume_to_mcap_ratio,
    volatility_flag
)
SELECT
    coin_id,
    symbol,
    name,
    current_price,
    market_cap,
    total_volume,
    price_change_pct_24h,

    -- Rank by market cap
    RANK() OVER (ORDER BY market_cap DESC NULLS LAST)
        AS market_cap_rank,

    -- What % of total market does this coin own?
    ROUND(
        market_cap * 100.0 / NULLIF(SUM(market_cap) OVER (), 0),
        4
    ) AS market_dominance_pct,

    -- Volume-to-market-cap ratio (liquidity signal)
    ROUND(
        total_volume::NUMERIC / NULLIF(market_cap, 0),
        6
    ) AS volume_to_mcap_ratio,

    -- Volatility flag based on 24h change
    CASE
        WHEN ABS(price_change_pct_24h) > 10 THEN 'HIGH'
        WHEN ABS(price_change_pct_24h) > 5  THEN 'MEDIUM'
        ELSE 'LOW'
    END AS volatility_flag

FROM raw_market_data
WHERE fetched_at = (
    SELECT MAX(fetched_at) FROM raw_market_data
);