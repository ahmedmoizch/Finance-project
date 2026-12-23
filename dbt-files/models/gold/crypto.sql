{{ config(schema='gold', materialized='table') }}

with silver_clean as (
    select
        upper(trim(symbol)) as symbol,
        upper(trim(currency)) as currency,
        lower(trim(source_exchange)) as source_exchange,
        trim(source_api) as source_api,
        cast(date as timestamp) as event_ts,
        cast(ingested_at as timestamp) as ingested_at,
        cast(last as decimal(24, 8)) as last_price,
        cast(lowest as decimal(24, 8)) as lowest_price,
        cast(highest as decimal(24, 8)) as highest_price,
        cast(last_btc as decimal(24, 12)) as last_btc,
        cast(daily_change_percentage as decimal(18, 8)) as daily_change_pct
    from {{ source('crypto_silver', 'crypto') }}
    where symbol is not null
      and last is not null
      and cast(last as double) > 0
      and cast(highest as double) >= cast(lowest as double)
),

deduped as (
    select
        *,
        row_number() over (
            partition by source_exchange, symbol, event_ts
            order by ingested_at desc
        ) as row_num
    from silver_clean
)

select
    concat(symbol, '/', currency) as market_pair,
    symbol,
    currency,
    source_exchange,
    source_api,
    event_ts,
    ingested_at,
    last_price,
    lowest_price,
    highest_price,
    last_btc,
    daily_change_pct,
    case
        when daily_change_pct > 0 then 'gainer'
        when daily_change_pct < 0 then 'loser'
        else 'flat'
    end as price_direction,
    rank() over (
        partition by source_exchange, event_ts
        order by daily_change_pct desc
    ) as daily_change_rank
from deduped
where row_num = 1