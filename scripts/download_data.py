import shutil
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

BASE_URL = "https://divvy-tripdata.s3.amazonaws.com"

RAW_DIR = Path("data/raw")
RAW_2019_DIR = RAW_DIR / "2019_q1"   # estructura antigua: va aparte

# Q1 (enero a marzo) de cada año desde 2021
YEARS_MONTHLY = [2021, 2022, 2023, 2024, 2025, 2026]

# Lista de (nombre del zip, carpeta de destino)
FILES = [
    ("Divvy_Trips_2019_Q1.zip", RAW_2019_DIR),
    ("Divvy_Trips_2020_Q1.zip", RAW_DIR),
]
for year in YEARS_MONTHLY:
    for month in ("01", "02", "03"):
        FILES.append((f"{year}{month}-divvy-tripdata.zip", RAW_DIR))

failed = []

for zip_name, target_dir in FILES:
    target_dir.mkdir(parents=True, exist_ok=True)
    zip_path = target_dir / zip_name

    if not zip_path.exists():
        print(f"Descargando {zip_name}...")
        try:
            urllib.request.urlretrieve(f"{BASE_URL}/{zip_name}", zip_path)
        except urllib.error.HTTPError as e:
            print(f"  ERROR {e.code}: no se pudo descargar {zip_name}")
            failed.append(zip_name)
            continue

    # Extraer solo los CSV, ignorando carpetas de metadatos como __MACOSX
    with zipfile.ZipFile(zip_path) as z:
        for member in z.namelist():
            if member.startswith("__MACOSX") or not member.lower().endswith(".csv"):
                continue
            target = target_dir / Path(member).name
            if not target.exists():
                with z.open(member) as src, open(target, "wb") as out:
                    shutil.copyfileobj(src, out)

    print(f"{zip_name} listo")

print()
if failed:
    print("Archivos que fallaron:", failed)
else:
    print("Todos los archivos se descargaron correctamente.")