with source as (

    select * from {{ source('raw', 'trips_2019_q1') }}

),

cleaned as (

    select
        cast(trip_id as varchar) as ride_id,
        cast(null as varchar) as rideable_type,
        cast(start_time as timestamp) as started_at,
        cast(end_time as timestamp) as ended_at,
        nullif(trim(from_station_name), '') as start_station_name,
        nullif(trim(from_station_id), '') as start_station_id,
        nullif(trim(to_station_name), '') as end_station_name,
        nullif(trim(to_station_id), '') as end_station_id,
        cast(null as double) as start_lat,
        cast(null as double) as start_lng,
        cast(null as double) as end_lat,
        cast(null as double) as end_lng,
        case usertype
            when 'Subscriber' then 'member'
            when 'Customer' then 'casual'
        end as user_type,
        filename as source_file
    from source

)

select *
from cleaned
where ride_id is not null