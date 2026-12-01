with products as (
    select * from {{ ref('stg_products') }}
),
translations as (
    select * from {{ source('raw', 'category_translation') }}
),
joined as (
    select
        p."product_id",
        p."category_name",
        t."product_category_name_english" as "category_name_english",
        p."name_length",
        p."description_length",
        p."photos_count",
        p."weight_g",
        p."length_cm",
        p."height_cm",
        p."width_cm"
    from products p
    left join translations t
        on p."category_name" = t."product_category_name"
)
select * from joined