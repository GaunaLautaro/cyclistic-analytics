import duckdb

con = duckdb.connect("cyclistic.duckdb", read_only=True)

print("RESUMEN POR AÑO Y TIPO DE USUARIO")
print(con.sql("select * from mart_user_summary_by_year").df().to_string(index=False))

print()
print("PERFIL POR DÍA DE LA SEMANA (2024)")
print(con.sql("""
    select user_type, day_of_week, total_rides, avg_ride_min
    from mart_weekday_profile
    where ride_year = 2024
    order by user_type, day_of_week_num
""").df().to_string(index=False))

con.close()