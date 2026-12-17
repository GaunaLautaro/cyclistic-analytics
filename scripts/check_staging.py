import duckdb

con = duckdb.connect("cyclistic.duckdb", read_only=True)

con.execute("""
    create temp view all_trips as
    select * from stg_trips_2019_q1
    union all by name
    select * from stg_trips
""")

print("VIAJES POR AÑO Y TIPO DE USUARIO")
print(con.sql("""
    select year(started_at) as anio, user_type, count(*) as viajes
    from all_trips
    group by 1, 2
    order by 1, 2
""").df().to_string(index=False))

print()
print("VIAJES FUERA DE ENERO-MARZO (por año)")
print(con.sql("""
    select year(started_at) as anio, count(*) as viajes
    from all_trips
    where month(started_at) not in (1, 2, 3)
    group by 1
    order by 1
""").df().to_string(index=False))

con.close()