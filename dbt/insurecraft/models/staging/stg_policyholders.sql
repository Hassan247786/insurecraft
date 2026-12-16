-- Clean and standardise policyholder data
with cleaned as (
    select
        upper({{ tidy('policy_id') }}) as policy_id,

        case lower({{ tidy('product') }})
            when 'buildings' then 'Buildings'
            when 'contents' then 'Contents'
            when 'buildings & contents' then 'Buildings & Contents'
            when 'buildings and contents' then 'Buildings & Contents'
            else null
        end as product,

        {{ normalise_postcode('postcode') }} as postcode,
        _source_row

    from {{ source('insurecraft_raw', 'raw_policyholders') }}
),

-- Rank duplicate policies by their original CSV order
ranked as (
    select
        policy_id,
        product,
        postcode,
        row_number() over (
            partition by policy_id
            order by _source_row
        ) as rn
    from cleaned
)

-- Keep the first occurrence of each policy
select
    policy_id,
    product,
    postcode
from ranked
where rn = 1