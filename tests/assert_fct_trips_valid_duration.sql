select ride_id
from {{ ref('fct_trips') }}
where ride_length_sec < 60 or ride_length_sec > 86400