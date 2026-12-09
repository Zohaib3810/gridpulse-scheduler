from fastapi.testclient import TestClient
from backend.api.main import app
from backend.core.grid_model import DEFAULT_TARIFF_24H
from backend.benchmarks.scenarios import RESIDENTIAL_TARIFF_24H

client = TestClient(app)


def test_get_scenarios_endpoint():
    response = client.get("/api/scenarios")
    assert response.status_code == 200
    data = response.json()
    assert "scenarios" in data
    assert "tariff_24h" in data
    assert len(data["tariff_24h"]) == 24
    assert data["currency"] == "PKR"
    assert data["tariff_24h"][0] == 22.4
    assert max(data["tariff_24h"]) == 98.0
    assert len(data["scenarios"]) >= 1


def test_default_and_residential_tariffs_match():
    assert RESIDENTIAL_TARIFF_24H == DEFAULT_TARIFF_24H


def test_optimize_charging_valid_fleet():
    payload = {
        "transformer_limit_kw": 15.0,
        "colony_size": 20,
        "iterations": 50,
        "limit": 15,
        "vehicles": [
            {"id": "EV-1", "arrival": 18, "departure": 7, "required_kwh": 18.0},
            {"id": "EV-2", "arrival": 17, "departure": 6, "required_kwh": 22.0},
            {"id": "EV-3", "arrival": 19, "departure": 8, "required_kwh": 14.0},
        ],
    }
    response = client.post("/api/optimize-charging", json=payload)
    assert response.status_code == 200

    body = response.json()
    assert body["status"] == "success"
    assert body["currency"] == "PKR"
    assert body["unmet_energy_kwh"] == 0.0
    assert len(body["hourly_load_kw"]) == 24
    assert len(body["schedule_matrix"]) == 3
    assert body["total_cost"] <= body["greedy_baseline"]["total_cost"]


def test_optimize_charging_rejects_empty_fleet():
    payload = {
        "transformer_limit_kw": 15.0,
        "vehicles": [],
    }
    response = client.post("/api/optimize-charging", json=payload)
    assert response.status_code == 400


def test_optimize_charging_rejects_missing_fleet():
    response = client.post(
        "/api/optimize-charging",
        json={"transformer_limit_kw": 15.0},
    )
    assert response.status_code == 400


def test_optimize_charging_rejects_invalid_hour_range():
    payload = {
        "transformer_limit_kw": 15.0,
        "vehicles": [
            {"id": "EV-BAD", "arrival": 25, "departure": 7, "required_kwh": 15.0}
        ],
    }
    response = client.post("/api/optimize-charging", json=payload)
    assert response.status_code == 422
