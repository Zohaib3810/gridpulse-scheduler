# GridPulse Scheduler

GridPulse is a full-stack EV charging scheduler. Its FastAPI backend uses an
Artificial Bee Colony (ABC) optimizer to schedule charging against a
time-of-use tariff while respecting vehicle parking windows, charger limits,
and a transformer capacity target. The React dashboard lets you edit a fleet,
select preset scenarios, run the optimizer, and inspect the resulting schedule.

## Requirements

- Python 3.12 or newer
- Node.js 20.19+ or 22.12+
- npm (included with Node.js)

## Run locally

Start the backend from the repository root in one terminal:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
python -m uvicorn backend.api.main:app --reload
```

If PowerShell prevents environment activation, run the virtual environment's
Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.api.main:app --reload
```

Start the frontend from the `frontend` directory in a second terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Vite opens the dashboard in your browser at <http://127.0.0.1:5173/>. Keep both
servers running while using the app. The backend API documentation is available
at <http://127.0.0.1:8000/docs>.

The frontend uses `http://127.0.0.1:8000` by default. To use another backend
address, set `VITE_API_URL` before starting Vite and allow that frontend origin
in the backend CORS configuration.

## Currency and tariff assumptions

The demo reports costs in PKR and tariffs in PKR/kWh. Its sample hourly rates
are converted from the original illustrative profile using an assumed rate of
PKR 280 per USD. These are presentation/demo values, not an official IESCO
tariff schedule; replace them with the current approved IESCO rates before
using the results as an official tariff estimate. Any custom tariff submitted
to the API must also be in PKR/kWh.

## Use the dashboard

1. Select one of the preset fleet scenarios or edit the vehicle fields.
2. Set the transformer limit and optimizer parameters if needed.
3. Select **Optimize charging**.
4. Review the cost and peak-load metrics, 24-hour load profile, and per-vehicle
   schedule.

Vehicle arrival and departure values are hours from 0 to 23. The parking window
includes the arrival hour and excludes the departure hour; when departure is
earlier than arrival, the window crosses midnight.

## API

| Method | Path                     | Purpose                             |
| ------ | ------------------------ | ----------------------------------- |
| `GET`  | `/`                      | Health check                        |
| `GET`  | `/api/scenarios`         | Preset scenarios and default tariff |
| `POST` | `/api/optimize-charging` | Optimize a submitted fleet          |
| `GET`  | `/docs`                  | Interactive OpenAPI documentation   |

The optimizer request accepts `vehicles`, `transformer_limit_kw`, `colony_size`,
`iterations`, `limit`, and an optional 24-hour `tariff`. The response contains
the optimized schedule, hourly load, cost, convergence history, and greedy
baseline. Empty fleets are rejected with HTTP 400; invalid field values are
rejected with HTTP 422.

## Tests and reports

Run the backend tests from the repository root:

```powershell
.\.venv\Scripts\python.exe -m pytest backend\tests -q
```

Generate benchmark comparisons and the convergence plot with:

```powershell
.\.venv\Scripts\python.exe -m backend.benchmarks.run_benchmarks
.\.venv\Scripts\python.exe -m results.convergence_plots
```

The benchmark report is written to `results/BENCHMARK_REPORT.md`; the
convergence chart is written to `results/convergence_curve.png`.

Build the frontend production bundle from `frontend`:

```powershell
npm run build
npm run format:check
```

Run `npm run format` from `frontend` to format frontend source and configuration.

## Project structure

```text
backend/
  api/          FastAPI routes and Pydantic request/response models
  core/         Grid model and ABC optimization engine
  benchmarks/   Preset fleets, baselines, and benchmark runner
  tests/        API integration and scheduler constraint tests
frontend/
  src/          React dashboard, entry point, and styles
  index.html    Vite application shell
results/        Benchmark report and convergence plotting script
docs/postman/   Postman API collection
```
