-- One row per customer_id (Olist issues a new one per order), so fct_orders and Power BI
-- keep joining on customer_id; lifetime metrics are per real person (customer_unique_id).
with customers as (
    select * from {{ ref('stg_customers') }}
),
orders as (
    select * from {{ ref('fct_orders') }}
),
customer_orders as (
    select
        c."customer_unique_id",
        count(distinct o."order_id")                    as total_orders,
        round(sum(o.total_payment)::numeric, 2)         as total_spent,
        round(avg(o.total_payment)::numeric, 2)         as avg_order_value,
        min(o."purchased_at")                           as first_order_at,
        max(o."purchased_at")                           as last_order_at
    from orders o
    join customers c on o."customer_id" = c."customer_id"
    group by c."customer_unique_id"
),
final as (
    select
        c."customer_id",
        c."customer_unique_id",
        c."city",
        c."state",
        c."zip_code",
        co.total_orders,
        co.total_spent,
        co.avg_order_value,
        co.first_order_at,
        co.last_order_at
    from customers c
    left join customer_orders co on c."customer_unique_id" = co."customer_unique_id"
)
select * from final
