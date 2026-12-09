# Illustrative PKR/kWh rates converted from the original profile at PKR 280/USD.
from backend.core.grid_model import DEFAULT_TARIFF_24H

RESIDENTIAL_TARIFF_24H = DEFAULT_TARIFF_24H

COMMERCIAL_SOLAR_TARIFF_24H = [
    33.60, 30.80, 30.80, 30.80, 33.60, 39.20,
    44.80, 42.00, 33.60, 25.20, 19.60, 16.80,
    16.80, 19.60, 25.20, 39.20, 67.20, 89.60,
    95.20, 84.00, 61.60, 44.80, 39.20, 36.40,
]

PRESET_SCENARIOS = [
    {
        "name": "Residential Night Rush",
        "description": "8 residential EVs plugging in between 17:00 and 20:00 with overnight deadlines.",
        "transformer_limit_kw": 20.0,
        "tariff_24h": RESIDENTIAL_TARIFF_24H,
        "vehicles": [
            {"id": "EV-1", "arrival": 17, "departure": 7, "required_kwh": 22},
            {"id": "EV-2", "arrival": 18, "departure": 6, "required_kwh": 26},
            {"id": "EV-3", "arrival": 18, "departure": 7, "required_kwh": 18},
            {"id": "EV-4", "arrival": 19, "departure": 8, "required_kwh": 24},
            {"id": "EV-5", "arrival": 17, "departure": 6, "required_kwh": 20},
            {"id": "EV-6", "arrival": 20, "departure": 7, "required_kwh": 16},
            {"id": "EV-7", "arrival": 18, "departure": 8, "required_kwh": 28},
            {"id": "EV-8", "arrival": 19, "departure": 7, "required_kwh": 22},
        ],
    },
    {
        "name": "Office Daytime Solar",
        "description": "6 workplace EVs charging during midday solar surplus hours (08:00 to 17:00).",
        "transformer_limit_kw": 18.0,
        "tariff_24h": COMMERCIAL_SOLAR_TARIFF_24H,
        "vehicles": [
            {"id": "EV-1", "arrival": 8, "departure": 17, "required_kwh": 20},
            {"id": "EV-2", "arrival": 9, "departure": 16, "required_kwh": 18},
            {"id": "EV-3", "arrival": 8, "departure": 18, "required_kwh": 24},
            {"id": "EV-4", "arrival": 10, "departure": 17, "required_kwh": 16},
            {"id": "EV-5", "arrival": 9, "departure": 17, "required_kwh": 22},
            {"id": "EV-6", "arrival": 8, "departure": 16, "required_kwh": 15},
        ],
    },
    {
        "name": "Tight Transformer Cap",
        "description": "High-demand fleet constrained by a strict 12 kW neighborhood transformer ceiling.",
        "transformer_limit_kw": 12.0,
        "tariff_24h": RESIDENTIAL_TARIFF_24H,
        "vehicles": [
            {"id": "EV-1", "arrival": 18, "departure": 8, "required_kwh": 24},
            {"id": "EV-2", "arrival": 19, "departure": 7, "required_kwh": 20},
            {"id": "EV-3", "arrival": 20, "departure": 8, "required_kwh": 22},
            {"id": "EV-4", "arrival": 18, "departure": 7, "required_kwh": 18},
        ],
    },
]