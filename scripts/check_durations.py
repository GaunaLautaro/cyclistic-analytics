import duckdb

con = duckdb.connect("cyclistic.duckdb", read_only=True)

print("TOTAL Q1 POR AÑO (tras filtrar enero-marzo)")
print(con.sql("""
    select ride_year, count(*) as viajes
    from int_trips_enriched
    group by 1 order by 1
""").df().to_string(index=False))

print()
print("DURACIONES SOSPECHOSAS POR AÑO")
print(con.sql("""
    select
        ride_year,
        count(*) filter (where ride_length_min < 0)  as negativas,
        count(*) filter (where ride_length_min = 0)  as cero,
        count(*) filter (where ride_length_min between 0.01 and 0.99) as menos_de_1_min,
        count(*) filter (where ride_length_min > 1440) as mas_de_24h
    from int_trips_enriched
    group by 1 order by 1
""").df().to_string(index=False))

con.close()