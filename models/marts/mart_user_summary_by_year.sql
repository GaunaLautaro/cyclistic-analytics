--Use by year and user type
select
    ride_year,
    user_type,
    count(*) as total_rides,
    round(avg(ride_length_min), 1) as avg_ride_min,
    round(median(ride_length_min), 1) as median_ride_min,
    round(100.0 * count(*) / sum(count(*)) over (partition by ride_year), 1) as pct_of_year_rides
from {{ ref('fct_trips') }}
group by ride_year, user_type
order by ride_year, user_type