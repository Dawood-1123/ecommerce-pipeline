with orders as (
    select * from {{ ref('stg_orders') }}
),
order_items as (
    select * from {{ ref('stg_order_items') }}
),
payments as (
    select * from {{ ref('stg_order_payments') }}
),
order_totals as (
    select
        "order_id",
        sum("price")      as total_price,
        sum("freight")    as total_freight,
        count(*)          as total_items
    from order_items
    group by "order_id"
),
payment_totals as (
    select
        "order_id",
        sum("amount")     as total_payment,
        count(distinct "payment_type") as payment_methods
    from payments
    group by "order_id"
),
final as (
    select
        o."order_id",
        o."customer_id",
        o."status",
        o."purchased_at",
        o."approved_at",
        o."delivered_carrier_at",
        o."delivered_customer_at",
        o."estimated_delivery_at",
        ot.total_items,
        ot.total_price,
        ot.total_freight,
        pt.total_payment,
        pt.payment_methods,
        {{ dbt.datediff('o."purchased_at"', 'o."delivered_customer_at"', 'day') }} as delivery_days
    from orders o
    left join order_totals ot on o."order_id" = ot."order_id"
    left join payment_totals pt on o."order_id" = pt."order_id"
)
select * from final