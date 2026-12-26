with base as (

    select
        *,
        date_diff('second', started_at, ended_at) as ride_length_sec
    from {{ ref('int_trips_unioned') }}

)

select
    *,
    round(ride_length_sec / 60.0, 2) as ride_length_min,
    dayname(started_at) as day_of_week,
    isodow(started_at) as day_of_week_num,
    hour(started_at) as start_hour
from base

--calcula la duración y los campos de fecha de la misma forma para todos los años.