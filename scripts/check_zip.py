import zipfile
from pathlib import Path

import duckdb

tmp = Path("data/tmp_check")
tmp.mkdir(parents=True, exist_ok=True)

with zipfile.ZipFile("data/raw/202601-divvy-tripdata.zip") as z:
    z.extract("202501-divvy-tripdata.csv", tmp)

con = duckdb.connect()
candidates = [
    ("CSV dentro del zip de enero 2026", tmp / "202501-divvy-tripdata.csv"),
    ("CSV de enero 2025 (data/raw)", Path("data/raw/202501-divvy-tripdata.csv")),
]

for label, path in candidates:
    filas, primero, ultimo = con.execute(
        f"SELECT COUNT(*), MIN(started_at), MAX(started_at) "
        f"FROM read_csv('{path.as_posix()}', all_varchar=true)"
    ).fetchone()
    print(label)
    print("  filas:", filas, "| primer viaje:", primero, "| último viaje:", ultimo)