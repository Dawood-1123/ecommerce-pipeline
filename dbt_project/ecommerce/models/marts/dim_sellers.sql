with sellers as (
    select * from {{ ref('stg_sellers') }}
),
order_items as (
    select * from {{ ref('stg_order_items') }}
),
seller_stats as (
    select
        "seller_id",
        count(distinct "order_id")      as total_orders,
        count(*)                        as total_items_sold,
        round(sum("price")::numeric, 2)          as total_revenue,
        round(avg("price")::numeric, 2)          as avg_item_price
    from order_items
    group by "seller_id"
),
final as (
    select
        s."seller_id",
        s."city",
        s."state",
        s."zip_code",
        ss.total_orders,
        ss.total_items_sold,
        ss.total_revenue,
        ss.avg_item_price
    from sellers s
    left join seller_stats ss on s."seller_id" = ss."seller_id"
)
select * from final