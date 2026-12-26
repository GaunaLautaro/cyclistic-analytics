with all_trips as (

    select * from {{ ref('stg_trips_2019_q1') }}

    union all by name

    select * from {{ ref('stg_trips') }}

)

select
    *,
    year(started_at) as ride_year
from all_trips
where month(started_at) in (1, 2, 3)

-- une las dos estructuras y se queda solo con enero a marzo, según la fecha real del viaje.