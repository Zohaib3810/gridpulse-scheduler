import numpy as np
from backend.core.grid_model import (
    OVERLOAD_PENALTY_PKR_PER_KW2,
    UNMET_ENERGY_PENALTY_PKR_PER_KWH,
    MicrogridEnvironment,
)


def greedy_asap_schedule(env: MicrogridEnvironment) -> dict:
    """Charges every EV at maximum rate immediately upon arrival."""
    schedule = np.zeros((env.num_vehicles, 24), dtype=float)
    for i, v in enumerate(env.vehicles):
        rem = float(v["required_kwh"])
        arr = int(v["arrival"])
        for offset in range(24):
            hr = (arr + offset) % 24
            if env.availability[i, hr] == 1 and rem > 0:
                charge = min(env.max_rate_kw, rem)
                schedule[i, hr] = charge
                rem -= charge

    hourly_load = np.sum(schedule, axis=0)
    cost = float(np.sum(hourly_load * env.tariff))
    overload_kw = float(np.max(np.maximum(0.0, hourly_load - env.transformer_limit)))
    return {
        "method": "Greedy ASAP",
        "total_cost": round(cost, 2),
        "peak_load_kw": round(float(np.max(hourly_load)), 2),
        "max_overload_kw": round(overload_kw, 2),
        "hourly_load_kw": hourly_load.round(2).tolist(),
    }


def random_valid_schedule(env: MicrogridEnvironment, samples: int = 3000) -> dict:
    """Evaluates random feasible schedules and returns the lowest-objective sample."""
    best_obj = float("inf")
    best_stats = None

    for _ in range(samples):
        sched = np.zeros((env.num_vehicles, 24), dtype=float)
        for i, v in enumerate(env.vehicles):
            active = np.where(env.availability[i] == 1)[0]
            if len(active) == 0:
                continue
            weights = np.random.dirichlet(np.ones(len(active)))
            alloc = weights * float(v["required_kwh"])
            sched[i, active] = np.clip(alloc, 0.0, env.max_rate_kw)

        hourly_load = np.sum(sched, axis=0)
        cost = float(np.sum(hourly_load * env.tariff))
        overloads = np.maximum(0.0, hourly_load - env.transformer_limit)
        unmet = sum(
            max(0.0, float(v["required_kwh"]) - float(np.sum(sched[i])))
            for i, v in enumerate(env.vehicles)
        )
        obj = (
            cost
            + float(np.sum(overloads**2) * OVERLOAD_PENALTY_PKR_PER_KW2)
            + unmet * UNMET_ENERGY_PENALTY_PKR_PER_KWH
        )

        if obj < best_obj:
            best_obj = obj
            best_stats = {
                "method": f"Random Search ({samples} samples)",
                "total_cost": round(cost, 2),
                "peak_load_kw": round(float(np.max(hourly_load)), 2),
                "max_overload_kw": round(float(np.max(overloads)), 2),
                "hourly_load_kw": hourly_load.round(2).tolist(),
            }

    return best_stats