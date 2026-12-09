# Time-of-Use ($/kWh) tariff profiles
RESIDENTIAL_TARIFF_24H = [
    0.08, 0.07, 0.07, 0.07, 0.08, 0.10,
    0.14, 0.16, 0.15, 0.13, 0.12, 0.12,
    0.13, 0.14, 0.16, 0.20, 0.28, 0.34,
    0.35, 0.32, 0.26, 0.18, 0.12, 0.09
]

COMMERCIAL_SOLAR_TARIFF_24H = [
    0.12, 0.11, 0.11, 0.11, 0.12, 0.14,
    0.16, 0.15, 0.12, 0.09, 0.07, 0.06,
    0.06, 0.07, 0.09, 0.14, 0.24, 0.32,
    0.34, 0.30, 0.22, 0.16, 0.14, 0.13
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