# Industrial Manufacturing Data Pipeline

A reproducible Python/SQL portfolio project demonstrating ingestion, validation, quarantine, relational storage and machine-level quality reporting for simulated manufacturing events.

## Problem and design
Manufacturing teams need reliable measurements before comparing defect rates. This prototype separates invalid records from valid observations rather than silently imputing sensor readings.

```mermaid
flowchart LR
 A[Synthetic CSV] --> B[Python validation]
 B --> C[Quarantine CSV]
 B --> D[SQLite events]
 D --> E[SQL aggregation]
 E --> F[KPI report and chart]
```

## Quick start
Python 3.10+ recommended. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python pipeline.py
python -m unittest -v
```

## Data dictionary
| Column | Meaning |
|---|---|
| event_id | Unique simulated observation ID |
| timestamp | Simulated observation time, 15-minute intervals |
| machine | M01, M02 or M03 |
| temperature_c | Simulated process temperature in Celsius |
| pressure_bar | Simulated pressure in bar |
| defect | Binary simulated quality outcome |

The generator uses seed 42 and deliberately injects 30 missing temperatures, 10 invalid pressures and 20 duplicate IDs. The validation ranges are illustrative, not industrial specifications. The raw dataset is regenerated on each run.

## Results
2,420 input rows; 2,360 accepted; 60 quarantined (2.48%). The SQL report gives defect rates of 4.50%, 4.66% and 8.77% for M01, M02 and M03 respectively. M03 warrants investigation in this simulated scenario; its elevated defect probability was deliberately built into the generator.

![Machine defect rates](outputs/defect_rates.png)

## Repository guide
- `pipeline.py`: generator, validation, SQLite loading and reporting.
- `analysis.sql`: machine-level KPI aggregation.
- `test_pipeline.py`: reconciliation, uniqueness and validity checks.
- `data/raw_events.csv`: reproducible synthetic input.
- `outputs/`: audit, quarantine, KPI report and chart. Database generated locally.

## Limitations and next steps
This is a batch prototype, not a production ETL system. It does not connect to equipment, handle schema drift, or implement incremental ingestion. Rejected records may bias the reported defect rates. Future work: schema validation, incremental loading, monitoring and real sensor data under appropriate permissions.

## Attribution
AI-assisted portfolio prototype. All data are synthetic; no employer data or affiliation is implied. Review and adapt the implementation before presenting it as personal work.
