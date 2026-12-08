-- Bronze: exactly what arrived. No cleaning, no opinions.
select * from {{ source('lake', 'orders') }}
