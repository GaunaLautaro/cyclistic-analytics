# Cyclistic Analytics Engineering

An analytics engineering pipeline built with **dbt** and **DuckDB** on top of eight years of public [Divvy](https://divvybikes.com/system-data) bike-share data (Chicago).

The project started as the capstone case of the Google Data Analytics course (*Cyclistic*, a fictional bike-share company). The original analysis cleaned two quarters by hand in a notebook. This repository turns that one-off cleaning into a **repeatable, tested and documented pipeline** that applies the same rules to every year.

> **Status: work in progress.** Raw, staging, intermediate and marts layers are built and tested (24 of 24 dbt checks passing). The dashboard and the cloud migration are next (see [Roadmap](#roadmap)).

## Business question

Cyclistic's marketing team wants to convert **casual riders** into **annual members**. To design that strategy, they need to understand how the two groups use the bikes differently: ride length, day of week, time of day and season.

## What the pipeline does

1. Downloads the first quarter (January to March) of every year from 2019 to 2026.
2. Loads the raw CSV files into DuckDB, untouched.
3. Standardises two different file structures into one common format (dbt staging).
4. Unions all years, keeps only trips that really started in Q1, and computes ride length the same way for every year (dbt intermediate).
5. Applies one validity rule to all years and builds analysis-ready tables (dbt marts).
6. Validates data quality with automated dbt tests at every stage.

**Why only Q1 of each year?** Eight full years would mean tens of millions of rows. Comparing the same quarter every year keeps the volume manageable and removes seasonal bias. Extending to all months only requires changing a list in `scripts/download_data.py`.

## Architecture

![dbt lineage graph](docs/lineage.png)

```
Divvy CSV files
      |
      v
  raw.trips                raw.trips_2019_q1        <- raw: loaded as text, untouched
      |                          |
      v                          v
  stg_trips             stg_trips_2019_q1           <- staging: rename, cast, standardise values
      |                          |
      +------------+-------------+
                   v
          int_trips_unioned                         <- union of all years, Q1 filter by started_at
                   |
                   v
          int_trips_enriched                        <- ride length, day of week, hour
                   |
                   v
              fct_trips                             <- valid trips only (60 s to 24 h)
                   |
        +----------+-----------+
        v                      v
 mart_user_summary_by_year   mart_weekday_profile   <- analysis-ready tables
```

| Layer | Materialization | Responsibility |
|---|---|---|
| **raw** | table | Data exactly as received. Everything is loaded as text so a type difference between files never breaks the load. |
| **staging** | view | One model per source structure. Renames columns, casts types, trims text, turns empty strings into nulls, maps user types to `member` / `casual`. No business rules. |
| **intermediate** | view | Unions the sources and computes fields shared by all years. |
| **marts** | table | Final tables for analysis and dashboards. Tables, because dashboards query them repeatedly. |

## Tech stack

- **Python 3.12**: download and load scripts
- **DuckDB**: local analytical database
- **dbt Core 1.12** with `dbt-duckdb`: transformations, tests and documentation
- **SQL**: all transformations
- **Git / GitHub**: version control
- Next: Power BI for the dashboard; planned: Snowflake and GitHub Actions

## Data

Source: public Divvy trip data (`divvy-tripdata.s3.amazonaws.com`), released under the Divvy Data License Agreement. The data files are **not** included in this repository.

| | Old structure | New structure |
|---|---|---|
| Period | Q1 2019 | Q1 2020 to Q1 2026 |
| Files | 1 | 19 |
| Rows | 365,069 | 3,859,406 |
| Key columns | `trip_id`, `start_time`, `from_station_name`, `usertype` | `ride_id`, `started_at`, `start_station_name`, `member_casual` |
| User values | `Subscriber`, `Customer` | `member`, `casual` |

After filtering to trips that started between January and March and applying the validity rule, `fct_trips` holds **4,133,821 trips**.

## Data quality: what I found and how I handled it

- **Two different file structures.** The 2019 file uses other column names and user labels. I wrote one staging model per structure instead of a single model with special cases.
- **A mislabeled file.** The zip for January 2026 contains a CSV named `202501-divvy-tripdata.csv` (a 2025 name). A naive extraction skips it because a file with that name already exists. I detected the missing month, checked the min and max timestamps to confirm the rows really are January 2026 (137,787 trips, not a copy of 2025), and renamed the file.
- **Trips from December 31 inside January files.** 76 trips started on 31 December of the previous year. Q1 is therefore filtered by the real `started_at` date, never by file name.
- **macOS metadata files inside zips** (`__MACOSX`) caused a UTF-8 decoding error. The extraction step now ignores them.
- **No duplicates.** `ride_id` is unique across all rows of both structures.
- **Invalid and suspicious ride lengths.** Negative, zero, very short and over-24-hour trips appear in several years (see below).

### Validity rule for trips

`fct_trips` keeps trips lasting **between 60 seconds and 24 hours**, the same rule for every year. This excludes 90,578 trips, **2.1%** of the Q1 total.

- Divvy documents that it removes trips under 60 seconds (possible false starts). The 2019 file follows that rule, but the 2020 to 2026 files still contain thousands of such trips. Applying one rule to all years keeps ride length comparable.
- The 24-hour upper bound is my own judgement call (likely unreturned bikes or system issues). It affects 0.09% of trips.
- A dbt test (`tests/assert_fct_trips_valid_duration.sql`) fails if an invalid trip ever reaches `fct_trips`.

## Tests

17 dbt data tests, all passing (`dbt build`: 7 models and 17 tests, 24 of 24 passed):

- `unique` and `not_null` on `ride_id` (staging and `fct_trips`)
- `not_null` on `started_at` and `user_type`
- `accepted_values` on `user_type` (`member`, `casual`) and on `rideable_type` (`classic_bike`, `electric_bike`, `docked_bike`)
- A custom test that guarantees every trip in `fct_trips` lasts between 60 seconds and 24 hours
- `not_null` on the measures of both marts

## Preliminary findings (descriptive, Q1 only)

These come from `mart_user_summary_by_year` and `mart_weekday_profile`.

- **Members are stable; casual riders converged towards them.** The median ride of members stays between about 7 and 9 minutes every year. Casual riders went from a 23.3-minute median in 2019 to 8.8 minutes in 2026.
- **The share of casual trips jumped in 2021 and then stabilised.** It was 6.3% in 2019, 30.0% in 2021 and around 23% from 2023 onwards.
- **Weekly patterns differ (2024).** Members ride mostly Tuesday to Thursday and only 21% of their trips fall on weekends. Casual riders concentrate on weekends (34% of their trips) with the longest rides.

**How to read these results:** they are descriptive, not causal. They cover only the winter quarter, so they may not represent the full year. 2020 and 2021 were affected by the pandemic. The definition of *casual* may have changed over time as Divvy introduced single rides and day passes, so part of the change between 2019 and later years could be a product change rather than a behaviour change. A natural hypothesis is utilitarian use (members) against recreational use (casual riders), but confirming it would need time-of-day analysis and more months.

## Project structure

```
.
├── dbt_project.yml
├── profiles.yml                # DuckDB connection (local file, no credentials)
├── requirements.txt
├── docs/
│   └── lineage.png             # dbt lineage graph
├── models/
│   ├── staging/                # sources.yml, stg_trips, stg_trips_2019_q1, tests
│   ├── intermediate/           # int_trips_unioned, int_trips_enriched
│   └── marts/                  # fct_trips, mart_user_summary_by_year, mart_weekday_profile, marts.yml
├── tests/
│   └── assert_fct_trips_valid_duration.sql
└── scripts/
    ├── download_data.py        # downloads and extracts the CSV files
    ├── load_raw.py             # loads CSVs into DuckDB (raw layer)
    ├── inspect_structure.py    # groups CSVs by column structure and shows category values
    ├── check_staging.py        # quality check across all years
    ├── check_durations.py      # counts suspicious ride lengths per year
    ├── check_marts.py          # prints the mart tables
    └── export_marts.py         # exports marts to CSV for the dashboard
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

python scripts/export_marts.py      # CSVs for the dashboard (data/exports)
```

DuckDB allows one writer at a time: close any SQL client connected to `cyclistic.duckdb` before running dbt.

## Design decisions

- **Raw loaded as text** (`all_varchar`), with types applied in staging, so the load never fails on type differences between years.
- **`filename` kept as `source_file`** to trace any row back to its CSV.
- **Ride length computed from timestamps** for all years, instead of using the 2019 `tripduration` column, so it is measured the same way everywhere.
- **Median next to the mean** in the marts, because a few very long trips inflate the average.
- **Columns that only exist in one structure** (coordinates and bike type in the new files, gender and birth year in 2019) are filled with typed nulls or left out, so both structures can be unioned.

## Known limitations

- Only Q1 of each year is loaded.
- Station IDs are not comparable between 2019 and later years, so stations can only be compared by name.
- The definition of a *casual* rider may have changed over time, so the share of casual riders across years should be interpreted with care.
- The validity thresholds (60 seconds and 24 hours) are judgement calls. I did not run a sensitivity analysis on them.
- The dashboard is not built yet.

## Roadmap

- [x] Raw layer for both structures
- [x] Staging models with passing tests
- [x] Intermediate layer: union of years, Q1 filter, ride length
- [x] Validity rule for trips, with a custom test
- [x] Marts that answer the business question
- [x] dbt documentation and lineage graph
- [ ] Dashboard in Power BI
- [ ] Time-of-day mart to test the utilitarian-versus-recreational hypothesis
- [ ] Migration to Snowflake and an incremental model
- [ ] GitHub Actions running `dbt build` on every pull request
