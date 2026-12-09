from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import numpy as np

from .schemas import OptimizationRequest, OptimizationResponse

# These imports become available as the other team branches are merged.
try:
    from backend.core.grid_model import MicrogridEnvironment, DEFAULT_TARIFF_24H
    from backend.core.abc_scheduler import ArtificialBeeColony

    HAS_CORE = True
except ImportError:
    HAS_CORE = False
    DEFAULT_TARIFF_24H = [
        0.08, 0.07, 0.07, 0.07, 0.08, 0.10,
        0.14, 0.16, 0.15, 0.13, 0.12, 0.12,
        0.13, 0.14, 0.16, 0.20, 0.28, 0.34,
        0.35, 0.32, 0.26, 0.18, 0.12, 0.09,
    ]

try:
    from backend.benchmarks.scenarios import PRESET_SCENARIOS
    from backend.benchmarks.baselines import greedy_asap_schedule

    HAS_BENCHMARKS = True
except ImportError:
    HAS_BENCHMARKS = False
    PRESET_SCENARIOS = {
        "residential_night": {
            "name": "Residential Night Rush (Default)",
            "transformer_limit_kw": 15.0,
            "vehicles": [
                {"id": "EV-1", "arrival": 18, "departure": 7, "required_kwh": 22.0},
                {"id": "EV-2", "arrival": 19, "departure": 6, "required_kwh": 18.0},
                {"id": "EV-3", "arrival": 17, "departure": 8, "required_kwh": 28.0},
                {"id": "EV-4", "arrival": 20, "departure": 7, "required_kwh": 15.0},
            ],
        }
    }

app = FastAPI(
    title="GridPulse Smart Microgrid Scheduler API",
    description="Artificial Bee Colony (ABC) EV Charging & Load-Balancing API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _parking_hours(arrival: int, departure: int) -> list[int]:
    if arrival < departure:
        return list(range(arrival, departure))
    return list(range(arrival, 24)) + list(range(0, departure))


def _fallback_greedy(vehicles: list[dict], tariff: list[float]) -> dict:
    """Build an ASAP charging baseline before the benchmarks branch is merged."""
    schedule = np.zeros((len(vehicles), 24), dtype=float)

    for i, vehicle in enumerate(vehicles):
        remaining = float(vehicle["required_kwh"])
        for hour in _parking_hours(vehicle["arrival"], vehicle["departure"]):
            charge_kw = min(7.4, remaining)
            schedule[i, hour] = charge_kw
            remaining -= charge_kw
            if remaining <= 1e-6:
                break

    hourly_load = np.sum(schedule, axis=0)
    total_cost = float(np.sum(hourly_load * np.asarray(tariff, dtype=float)))
    return {
        "total_cost": round(total_cost, 2),
        "peak_load_kw": round(float(np.max(hourly_load)), 2),
        "hourly_load_kw": hourly_load.round(2).tolist(),
        "schedule_matrix": schedule.round(2).tolist(),
    }


@app.get("/")
def health_check():
    return {
        "service": "GridPulse Scheduler API",
        "status": "running",
        "core_module_loaded": HAS_CORE,
        "benchmarks_module_loaded": HAS_BENCHMARKS,
    }


@app.get("/api/scenarios")
def get_scenarios():
    return {
        "scenarios": PRESET_SCENARIOS,
        "default_tariff_24h": DEFAULT_TARIFF_24H,
    }


@app.post("/api/optimize-charging", response_model=OptimizationResponse)
def optimize_charging(payload: OptimizationRequest):
    vehicles_data = [vehicle.model_dump() for vehicle in payload.vehicles]
    tariff = payload.tariff if payload.tariff is not None else DEFAULT_TARIFF_24H

    for vehicle in vehicles_data:
        if vehicle["arrival"] == vehicle["departure"]:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Vehicle {vehicle['id']} arrival and departure hours "
                    "cannot be identical."
                ),
            )

        available_hours = _parking_hours(vehicle["arrival"], vehicle["departure"])
        max_energy = 7.4 * len(available_hours)
        if vehicle["required_kwh"] > max_energy:
            raise HTTPException(
                status_code=422,
                detail=(
                    f"Vehicle {vehicle['id']} needs {vehicle['required_kwh']} kWh, "
                    f"but its parking window supports at most {max_energy:.1f} kWh "
                    "at 7.4 kW."
                ),
            )

    if HAS_CORE:
        env = MicrogridEnvironment(
            vehicles=vehicles_data,
            transformer_limit_kw=payload.transformer_limit_kw,
            tariff=tariff,
        )
        solver = ArtificialBeeColony(
            env=env,
            colony_size=payload.colony_size,
            iterations=payload.iterations,
            limit=payload.limit,
        )
        result = solver.solve()
        greedy = (
            greedy_asap_schedule(env)
            if HAS_BENCHMARKS
            else _fallback_greedy(vehicles_data, tariff)
        )
    else:
        greedy = _fallback_greedy(vehicles_data, tariff)
        result = {
            "status": "fallback",
            "total_cost": greedy["total_cost"],
            "objective_score": greedy["total_cost"],
            "peak_load_kw": greedy["peak_load_kw"],
            "unmet_energy_kwh": 0.0,
            "hourly_load_kw": greedy["hourly_load_kw"],
            "schedule_matrix": greedy["schedule_matrix"],
            "convergence_history": [greedy["total_cost"]],
        }

    return {
        **result,
        "greedy_baseline": {
            "total_cost": greedy["total_cost"],
            "peak_load_kw": greedy["peak_load_kw"],
            "hourly_load_kw": greedy["hourly_load_kw"],
        },
        "tariff_24h": tariff,
    }
