# Cyclistic Analytics Engineering

An analytics engineering pipeline built with **dbt** and **DuckDB** on top of eight years of public [Divvy](https://divvybikes.com/system-data) bike-share data (Chicago).

The project started as the capstone case of the Google Data Analytics course (*Cyclistic*, a fictional bike-share company). The original analysis cleaned two quarters by hand in a notebook. This repository turns that one-off cleaning into a **repeatable, tested and documented pipeline** that applies the same rules to every year.

> **Status: work in progress.** Raw and staging layers are complete and tested. The intermediate layer is written and being validated. Marts, dashboard and the cloud migration are planned (see [Roadmap](#roadmap)).

## Business question

Cyclistic's marketing team wants to convert **casual riders** into **annual members**. To design that strategy, they need to understand how the two groups use the bikes differently: ride length, day of week, time of day, stations and season.

## What the pipeline does

1. Downloads the first quarter (January to March) of every year from 2019 to 2026.
2. Loads the raw CSV files into DuckDB, untouched.
3. Standardises two different file structures into one common format (dbt staging).
4. Validates data quality with automated dbt tests.
5. Applies business rules once, for all years (dbt intermediate and marts).

**Why only Q1 of each year?** Eight full years would mean tens of millions of rows. Comparing the same quarter every year keeps the volume manageable and removes seasonal bias (a Chicago winter is not comparable with its summer). Extending to all months only requires changing a list in `scripts/download_data.py`.

## Architecture

```
Divvy CSV files
      |
      v
  raw.trips                raw.trips_2019_q1        <- raw layer (loaded as text, untouched)
      |                          |
      v                          v
  stg_trips             stg_trips_2019_q1           <- staging: rename, cast, standardise values
      |                          |
      +------------+-------------+
                   v
          int_trips_unioned                         <- intermediate: union all years, Q1 filter
                   |
                   v
          int_trips_enriched                        <- ride length, day of week, hour
                   |
                   v
        marts + dashboard (planned)
```

| Layer | Responsibility |
|---|---|
| **raw** | Data exactly as received. Everything is loaded as text so a type difference between files never breaks the load. |
| **staging** | One model per source structure. Renames columns, casts types, trims text, turns empty strings into nulls, maps user types to `member` / `casual`. No business rules. |
| **intermediate** | Unions the sources and applies logic shared by all years. |
| **marts** | Final tables ready for analysis and dashboards (planned). |

## Tech stack

- **Python 3.12**: download and load scripts
- **DuckDB**: local analytical database
- **dbt Core 1.12** with `dbt-duckdb`: transformations, tests and documentation
- **SQL**: all transformations
- **Git / GitHub**: version control
- Planned: Snowflake, Power BI or Tableau, GitHub Actions

## Data

Source: public Divvy trip data (`divvy-tripdata.s3.amazonaws.com`), released under the Divvy Data License Agreement. The data files are **not** included in this repository.

| | Old structure | New structure |
|---|---|---|
| Period | Q1 2019 | Q1 2020 to Q1 2026 |
| Files | 1 | 19 |
| Rows | 365,069 | 3,859,406 |
| Key columns | `trip_id`, `start_time`, `from_station_name`, `usertype` | `ride_id`, `started_at`, `start_station_name`, `member_casual` |
| User values | `Subscriber`, `Customer` | `member`, `casual` |

## Data quality: what I found and how I handled it

- **Two different file structures.** The 2019 file uses other column names and user labels. I wrote one staging model per structure instead of a single model with special cases.
- **A mislabeled file.** The zip for January 2026 contains a CSV named `202501-divvy-tripdata.csv` (a 2025 name). A naive extraction skips it because a file with that name already exists. I detected the missing month, checked the min and max timestamps to confirm the rows really are January 2026 (137,787 trips, not a copy of 2025), and renamed it.
- **Trips from December 31 inside January files.** 76 trips started on 31 December of the previous year. Q1 is therefore filtered by the real `started_at` date, never by file name.
- **macOS metadata files inside zips** (`__MACOSX`) caused a UTF-8 decoding error. The extraction step now ignores them.
- **No duplicates.** `ride_id` is unique across all 3.9 million rows of the new structure.

## Tests

11 dbt data tests across the two staging models, all passing (`dbt build`: 2 models + 11 tests, 13 of 13 passed):

- `unique` and `not_null` on `ride_id`
- `not_null` on `started_at` and `user_type`
- `accepted_values` on `user_type` (`member`, `casual`) and on `rideable_type` (`classic_bike`, `electric_bike`, `docked_bike`)

## Project structure

```
.
├── dbt_project.yml
├── profiles.yml                # DuckDB connection (local file, no credentials)
├── requirements.txt
├── models/
│   ├── staging/
│   │   ├── sources.yml
│   │   ├── stg_trips.sql
│   │   ├── stg_trips_2019_q1.sql
│   │   └── stg_trips.yml       # descriptions and tests
│   ├── intermediate/           # int_trips_unioned, int_trips_enriched
│   └── marts/                  # planned
└── scripts/
    ├── download_data.py        # downloads and extracts the CSV files
    ├── load_raw.py             # loads CSVs into DuckDB (raw layer)
    ├── inspect_structure.py    # groups CSVs by column structure and shows category values
    └── check_staging.py        # quality check across all years
```

## How to run

Requires Python 3.12. Commands are for Windows PowerShell.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python scripts/download_data.py     # download Divvy files into data/raw
python scripts/load_raw.py          # load into DuckDB (cyclistic.duckdb)

dbt debug                           # check the connection
dbt build                           # run models and tests
dbt docs generate
dbt docs serve                      # browse documentation and lineage
```

DuckDB allows one writer at a time: close any SQL client connected to `cyclistic.duckdb` before running dbt.

## Design decisions

- **Raw loaded as text** (`all_varchar`), with types applied in staging, so the load never fails on type differences between years.
- **`filename` kept as `source_file`** to trace any row back to its CSV.
- **Ride length computed from timestamps** for all years, instead of using the 2019 `tripduration` column, so it is measured the same way everywhere.
- **Columns that only exist in one structure** (coordinates and bike type in the new files, gender and birth year in 2019) are filled with typed nulls or left out, so both structures can be unioned.

## Known limitations

- Only Q1 of each year is loaded.
- Station ids are not comparable between 2019 and later years, so stations can only be compared by name.
- The definition of a *casual* rider may have changed over time (Divvy introduced single rides and day passes), so the share of casual riders across years should be interpreted with care.
- Marts and dashboard are not built yet.

## Roadmap

- [x] Raw layer for both structures
- [x] Staging models with 11 passing tests
- [x] Push to GitHub
- [ ] Intermediate layer: union of years, Q1 filter, ride length
- [ ] Data-driven rules for invalid trips (negative, zero or over 24 hours)
- [ ] Marts that answer the business question
- [ ] dbt documentation and lineage screenshot
- [ ] Dashboard in Power BI or Tableau
- [ ] Migration to Snowflake and an incremental model
- [ ] GitHub Actions running `dbt build` on every pull request
