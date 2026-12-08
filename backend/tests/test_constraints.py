import numpy as np
import pytest
from backend.core.grid_model import MicrogridEnvironment, DEFAULT_TARIFF_24H
from backend.core.abc_scheduler import ArtificialBeeColony


@pytest.fixture
def sample_overnight_fleet():
    return [
        {"id": "EV-1", "arrival": 18, "departure": 7, "required_kwh": 20.0},
        {"id": "EV-2", "arrival": 17, "departure": 6, "required_kwh": 24.0},
        {"id": "EV-3", "arrival": 20, "departure": 8, "required_kwh": 16.0},
    ]


def test_availability_mask_overnight_and_daytime():
    fleet = [
        {"id": "Night-EV", "arrival": 22, "departure": 4, "required_kwh": 12.0},
        {"id": "Day-EV", "arrival": 9, "departure": 15, "required_kwh": 15.0},
    ]
    env = MicrogridEnvironment(fleet, transformer_limit_kw=15.0)

    # Night-EV parked at 22, 23, 0, 1, 2, 3 (6 hours)
    assert np.sum(env.availability[0]) == 6
    assert env.availability[0, 22] == 1
    assert env.availability[0, 3] == 1
    assert env.availability[0, 4] == 0
    assert env.availability[0, 14] == 0

    # Day-EV parked at 9, 10, 11, 12, 13, 14 (6 hours)
    assert np.sum(env.availability[1]) == 6
    assert env.availability[1, 9] == 1
    assert env.availability[1, 14] == 1
    assert env.availability[1, 15] == 0


def test_zero_charging_outside_parked_hours(sample_overnight_fleet):
    env = MicrogridEnvironment(sample_overnight_fleet, transformer_limit_kw=15.0)
    solver = ArtificialBeeColony(env, colony_size=20, iterations=50, limit=15)
    result = solver.solve()

    schedule = np.array(result["schedule_matrix"])
    unparked_mask = 1 - env.availability
    assert np.all(schedule * unparked_mask == 0.0), "EV charged outside parked hours!"


def test_charger_max_rate_ceiling(sample_overnight_fleet):
    env = MicrogridEnvironment(sample_overnight_fleet, transformer_limit_kw=20.0)
    solver = ArtificialBeeColony(env, colony_size=20, iterations=50, limit=15)
    result = solver.solve()

    schedule = np.array(result["schedule_matrix"])
    assert np.all(schedule >= 0.0)
    assert np.all(schedule <= env.max_rate_kw + 1e-6), "Exceeded 7.4 kW charger ceiling!"


def test_energy_conservation_and_zero_unmet_kwh(sample_overnight_fleet):
    env = MicrogridEnvironment(sample_overnight_fleet, transformer_limit_kw=15.0)
    solver = ArtificialBeeColony(env, colony_size=30, iterations=80, limit=20)
    result = solver.solve()

    schedule = np.array(result["schedule_matrix"])
    assert result["unmet_energy_kwh"] == 0.0

    for idx, ev in enumerate(sample_overnight_fleet):
        delivered_kwh = float(np.sum(schedule[idx]))
        assert delivered_kwh == pytest.approx(ev["required_kwh"], abs=0.05)


def test_convergence_history_is_non_increasing(sample_overnight_fleet):
    env = MicrogridEnvironment(sample_overnight_fleet, transformer_limit_kw=15.0)
    solver = ArtificialBeeColony(env, colony_size=20, iterations=40, limit=15)
    result = solver.solve()

    history = result["convergence_history"]
    assert len(history) == 40
    assert history[-1] <= history[0]
    assert len(DEFAULT_TARIFF_24H) == 24
