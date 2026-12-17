with source as (

    select * from {{ source('raw', 'trips') }}

),

cleaned as (

    select
        ride_id,
        rideable_type,
        cast(started_at as timestamp) as started_at,
        cast(ended_at as timestamp) as ended_at,
        nullif(trim(start_station_name), '') as start_station_name,
        nullif(trim(start_station_id), '') as start_station_id,
        nullif(trim(end_station_name), '') as end_station_name,
        nullif(trim(end_station_id), '') as end_station_id,
        cast(start_lat as double) as start_lat,
        cast(start_lng as double) as start_lng,
        cast(end_lat as double) as end_lat,
        cast(end_lng as double) as end_lng,
        member_casual as user_type,
        filename as source_file
    from source

)

select *
from cleaned
where ride_id is not null