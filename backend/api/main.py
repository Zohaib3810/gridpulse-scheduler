from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.benchmarks.baselines import greedy_asap_schedule
from backend.benchmarks.scenarios import PRESET_SCENARIOS
from backend.core.abc_scheduler import ArtificialBeeColony
from backend.core.grid_model import (
    CURRENCY_CODE,
    DEFAULT_TARIFF_24H,
    MicrogridEnvironment,
)
from .schemas import OptimizationRequest, OptimizationResponse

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


@app.get("/")
def health_check():
    return {
        "service": "GridPulse Scheduler API",
        "status": "running",
        "core_module_loaded": True,
        "benchmarks_module_loaded": True,
        "currency": CURRENCY_CODE,
    }


@app.get("/api/scenarios")
def get_scenarios():
    return {
        "scenarios": PRESET_SCENARIOS,
        "tariff_24h": DEFAULT_TARIFF_24H,
        "default_tariff_24h": DEFAULT_TARIFF_24H,
        "currency": CURRENCY_CODE,
    }


@app.post("/api/optimize-charging", response_model=OptimizationResponse)
def optimize_charging(payload: OptimizationRequest):
    if not payload.vehicles:
        raise HTTPException(
            status_code=400,
            detail="At least one vehicle is required.",
        )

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
    greedy = greedy_asap_schedule(env)

    return {
        **result,
        "greedy_baseline": {
            "total_cost": greedy["total_cost"],
            "peak_load_kw": greedy["peak_load_kw"],
            "hourly_load_kw": greedy["hourly_load_kw"],
        },
        "tariff_24h": tariff,
        "currency": CURRENCY_CODE,
    }
