# GeoTech Account Takeover: Fraud Investigation

Investigation of suspected account takeover across three customers (Thao, Minh, Lan) at a fictional company, GeoTech. The project checks data quality, measures travel between consecutive transactions, finds devices shared across customers, and proposes a new detection signal. The written answers (Parts 1 to 3, including the AI agent design) are in [`docs/writeup.md`](docs/writeup.md).

## Quick start

Requires Python 3.10+ (tested on Python 3.13, Windows). Run all commands from the project root.

```bash
# 1. Install dependencies
python -m pip install -r requirements.txt

# 2. Run the full pipeline
python run.py

# 3. Run the unit tests
python -m pytest -v
```

On Windows, `py` can be used instead of `python`.

## What `run.py` does

1. Loads `data/transactions.csv`
2. Runs data-quality checks (latitude, longitude, IP address, device ID, timestamp) and flags invalid values
3. Runs a SQL query (DuckDB) listing devices used by more than one customer
4. Computes distance, time difference and implied speed from each customer's previous transaction
5. Flags transactions whose implied speed exceeds a physically plausible threshold (impossible travel)

Results are printed in the terminal and saved to `output/`:

| File | Contents |
|---|---|
| `output/validation.csv` | Each transaction with its data-quality flags |
| `output/sql_output.csv` | Devices shared across customers, with customer names |
| `output/calculations.csv` | Distance (km), time difference (hours) and implied speed (km/h) |
| `output/flagged_impossible_speed.csv` | Travel metrics with the impossible-travel flag |

## Adding new data

To add a transaction, append a row to `data/transactions.csv` (same columns and formats) and rerun:

```bash
python run.py
```

No code changes are needed. Invalid values in the new row are flagged rather than crashing the pipeline.

Expected formats:
- `time_gmt7`: `YYYY-MM-DD HH:MM`, in Vietnam time (GMT+7)
- `latitude` / `longitude`: decimal degrees
- `ip_address`: IPv4 or IPv6
- `device_id`: MAC address (`AA:BB:CC:DD:EE:FF`) or UUID (8-4-4-4-12)

## Repository structure

```
├── README.md
├── requirements.txt
├── run.py                    # entry point: runs the full pipeline
├── data/
│   ├── customers.csv
│   └── transactions.csv      # transcribed from the case brief
├── src/
│   ├── validate.py           # data-quality checks + run_all_invalid wrapper
│   ├── geo.py                # distance, time difference, implied speed
│   ├── shared_devices.sql    # SQL: devices used by more than one customer
│   ├── shared_devices.py     # runs the SQL query with DuckDB
│   └── signal.py             # Part 2 signal: impossible travel
├── tests/
│   └── test_validate.py      # unit tests for the data-quality checks
├── output/                   # generated results (see table above)
└── docs/
    └── writeup.md            # answers to Parts 1 to 3
```

## Key assumptions

- All timestamps are in GMT+7 as stated in the case, so time differences need no timezone conversion.
- Invalid values (e.g. a latitude outside -90 to 90) are flagged, not corrected or removed.
- Distance and speed are only computed when both the current and the previous transaction have valid coordinates. Each customer's first transaction has no previous point, so its distance and speed are empty.
- Distance is the great-circle (haversine) distance; implied speed is distance divided by time between transactions.
- The impossible-travel threshold is 965 km/h (about the upper cruising speed of a commercial jet). It is a parameter of `impossible_travel()` and can be changed. Because straight-line speed ignores airport time, this threshold is conservative.
- Two transactions in the same minute at different places give an infinite speed and are flagged; at the same place they give no speed and are not flagged.

## Notes

- `src/__init__.py` makes `src` a regular package. This avoids a clash with other installed packages named `src` (e.g. Stata's `pystata`).
- Close any `output/` file opened in Excel before rerunning; Excel locks files on Windows.
- AI tool usage is described in [`docs/writeup.md`](docs/writeup.md).
