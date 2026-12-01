with customers as (
    select * from {{ ref('stg_customers') }}
),
orders as (
    select * from {{ ref('fct_orders') }}
),
customer_orders as (
    select
        "customer_id",
        count(distinct "order_id")          as total_orders,
        round(sum(total_payment)::numeric, 2)        as total_spent,
        round(avg(total_payment)::numeric, 2)        as avg_order_value,
        min("purchased_at")                 as first_order_at,
        max("purchased_at")                 as last_order_at
    from orders
    group by "customer_id"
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
    left join customer_orders co on c."customer_id" = co."customer_id"
)
select * from final