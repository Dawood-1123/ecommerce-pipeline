with orders as (
    select * from {{ ref('fct_orders') }}
),
final as (
    select
        date_trunc('month', "purchased_at"::timestamp)  as month,
        count(distinct "order_id")                      as total_orders,
        count(distinct "customer_id")                   as unique_customers,
        round(sum(total_payment)::numeric, 2)                    as total_revenue,
        round(avg(total_payment)::numeric, 2)                    as avg_order_value,
        round(avg(delivery_days)::numeric, 1)                    as avg_delivery_days
    from orders
    where "status" = 'delivered'
    group by 1
    order by 1
)
select * from final