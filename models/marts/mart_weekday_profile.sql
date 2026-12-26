--Use by weekday
select
    ride_year,
    user_type,
    day_of_week_num,
    day_of_week,
    count(*) as total_rides,
    round(avg(ride_length_min), 1) as avg_ride_min
from {{ ref('fct_trips') }}
group by ride_year, user_type, day_of_week_num, day_of_week
order by ride_year, user_type, day_of_week_num