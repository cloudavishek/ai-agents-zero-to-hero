-- A singular test: returns rows only when something is wrong.
select order_day, store, count(*) as n
from {{ ref('fct_daily_sales') }}
group by 1, 2
having count(*) > 1
