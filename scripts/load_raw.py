import duckdb

con = duckdb.connect("cyclistic.duckdb")
con.execute("CREATE SCHEMA IF NOT EXISTS raw")

# Estructura nueva: Q1 2020 y Q1 2021 a 2026 (archivos en data/raw)
con.execute("""
    CREATE OR REPLACE TABLE raw.trips AS
    SELECT *
    FROM read_csv(
        'data/raw/*.csv',
        all_varchar = true,
        union_by_name = true,
        filename = true
    )
""")

# Estructura antigua: Q1 2019 (archivos en data/raw/2019_q1)
con.execute("""
    CREATE OR REPLACE TABLE raw.trips_2019_q1 AS
    SELECT *
    FROM read_csv(
        'data/raw/2019_q1/*.csv',
        all_varchar = true,
        filename = true
    )
""")

print("raw.trips (estructura nueva):")
for fila in con.execute(
    "SELECT filename, COUNT(*) FROM raw.trips GROUP BY 1 ORDER BY 1"
).fetchall():
    print("  ", fila)
print("  TOTAL:", con.execute("SELECT COUNT(*) FROM raw.trips").fetchone()[0])

print("raw.trips_2019_q1 (estructura antigua):")
print("  ", con.execute("SELECT COUNT(*) FROM raw.trips_2019_q1").fetchone())

con.close()