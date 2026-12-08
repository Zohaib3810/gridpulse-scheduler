# GridPulse: Smart Microgrid Load Balancing & EV Charging Scheduler

**GridPulse** is a full-stack smart-grid charging optimizer built by **Team E** using **Artificial Bee Colony (ABC)** optimization, **FastAPI**, and **React**. It shifts electric vehicle (EV) charging demand away from expensive evening peak hours into low-tariff overnight slots while respecting local transformer limits and every vehicle's departure deadline.

---

## System Architecture

```text
gridpulse-scheduler/
├── README.md                          # Project setup, API contract & QA guide (Umair Zahid)
├── backend/
│   ├── requirements.txt               # Python dependencies
│   ├── core/                          # ABC Swarm Optimization Engine (Muhammad Zohaib)
│   │   ├── grid_model.py              # 24-hour Time-of-Use tariff & parking availability mask
│   │   └── abc_scheduler.py           # Employed, Onlooker & Scout bee phases + energy repair
│   ├── api/                           # REST API Layer (Hamza Javed)
│   │   ├── schemas.py                 # Pydantic request/response validation
│   │   └── main.py                    # FastAPI routes (/api/scenarios, /api/optimize-charging)
│   ├── benchmarks/                    # Datasets & Baselines (Obaidullah Shahid)
│   │   ├── scenarios.py               # Preset EV fleet datasets
│   │   └── baselines.py               # Greedy ASAP & Random Schedule benchmarks
│   └── tests/                         # Automated QA Suite (Umair Zahid)
│       ├── test_constraints.py        # Core swarm & physical charger constraint unit tests
│       └── test_api_integration.py    # FastAPI endpoint & edge-case integration tests
├── frontend/                          # Interactive Dashboard (Mudassir Sabri)
│   └── src/App.jsx                    # Fleet editor, parameter sliders & 24-hr load charts
├── docs/postman/                      # Shared Team E Postman Collection
└── results/                           # Convergence curves & benchmark reports
