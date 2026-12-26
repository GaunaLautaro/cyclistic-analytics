from pathlib import Path

import duckdb

out_dir = Path("data/exports")
out_dir.mkdir(parents=True, exist_ok=True)

con = duckdb.connect("cyclistic.duckdb", read_only=True)

for table in ("mart_user_summary_by_year", "mart_weekday_profile"):
    path = (out_dir / f"{table}.csv").as_posix()
    con.execute(f"COPY (SELECT * FROM {table}) TO '{path}' (HEADER, DELIMITER ',')")
    print("Exportado:", path)

con.close()