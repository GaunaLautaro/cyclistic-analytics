-- Tabla de hechos con los viajes validos
select *
from {{ ref('int_trips_enriched') }}
where ride_length_sec between 60 and 86400