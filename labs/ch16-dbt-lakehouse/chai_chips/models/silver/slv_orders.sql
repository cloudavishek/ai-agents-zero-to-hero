-- Silver: one row per order (its latest version), typed and tidied.
with ranked as (
    select *,
           row_number() over (partition by order_id order by updated_at desc) as version_rank
    from {{ ref('brz_orders') }}
)
select
    order_id,
    trim(store)                    as store,
    trim(product)                  as product,
    cast(qty as integer)           as qty,
    cast(amount as decimal(10, 2)) as amount,
    lower(status)                  as status,
    cast(created_at as timestamp)  as created_at,
    cast(created_at as date)       as order_day,
    cast(updated_at as timestamp)  as updated_at
from ranked
where version_rank = 1
