-- Gold: what the dashboard (and Yantra) actually asks for.
select
    o.order_day,
    o.store,
    s.city,
    count(*)                                                  as orders,
    sum(case when o.status = 'paid' then o.amount else 0 end) as revenue,
    sum(case when o.status = 'refunded' then 1 else 0 end)    as refunds
from {{ ref('slv_orders') }} o
join {{ ref('stores') }} s on s.store = o.store
group by 1, 2, 3
