import csv
from collections import defaultdict
from pathlib import Path

import duckdb

RAW_DIR = Path("data/raw")


def read_header(path):
    """Lee la primera línea del CSV; si no es UTF-8, avisa y usa latin-1."""
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            return tuple(next(csv.reader(f))), "utf-8"
    except UnicodeDecodeError:
        with open(path, "rb") as f:
            raw_start = f.read(80)
        print(f"AVISO: {path.name} no es UTF-8. Primeros bytes: {raw_start!r}")
        with open(path, encoding="latin-1", newline="") as f:
            return tuple(next(csv.reader(f))), "latin-1"


# Agrupar los CSV por su cabecera (nombres de columnas)
groups = defaultdict(list)
encodings = {}
for path in sorted(RAW_DIR.rglob("*.csv")):
    header, enc = read_header(path)
    groups[header].append(path)
    encodings[path] = enc

print()
con = duckdb.connect()

for i, (header, files) in enumerate(groups.items(), start=1):
    print("=" * 70)
    print(f"ESTRUCTURA {i}  ({len(files)} archivos)")
    print("Columnas:", ", ".join(header))
    print("Archivos:", ", ".join(p.name for p in files))
    print("Codificaciones:", sorted({encodings[p] for p in files}))

    file_list = ", ".join(repr(p.as_posix()) for p in files)
    enc_option = ", encoding='latin-1'" if any(encodings[p] == "latin-1" for p in files) else ""

    for col in ("member_casual", "usertype", "rideable_type"):
        if col in header:
            query = (
                f'SELECT "{col}", COUNT(*) AS n '
                f"FROM read_csv([{file_list}], all_varchar=true{enc_option}) "
                f"GROUP BY 1 ORDER BY 2 DESC"
            )
            try:
                print(f"Valores de {col}:", con.execute(query).fetchall())
            except Exception as e:
                print(f"No se pudo leer {col}: {e}")