
import numpy as np

CURRENCY_CODE = "PKR"
OVERLOAD_PENALTY_PKR_PER_KW2 = 14_000.0
UNMET_ENERGY_PENALTY_PKR_PER_KWH = 28_000.0

# Illustrative rates converted from the original profile at PKR 280 per USD.
DEFAULT_TARIFF_24H = [
    22.40, 19.60, 19.60, 19.60, 22.40, 28.00,
    39.20, 44.80, 42.00, 36.40, 33.60, 33.60,
    36.40, 39.20, 44.80, 56.00, 78.40, 95.20,
    98.00, 89.60, 72.80, 50.40, 33.60, 25.20,
]


class MicrogridEnvironment:
    def __init__(
        self,
        vehicles: list[dict],
        transformer_limit_kw: float = 15.0,
        tariff: list[float] | None = None,
    ):
        self.vehicles = vehicles
        self.num_vehicles = len(vehicles)
        self.transformer_limit = float(transformer_limit_kw)
        self.tariff = np.array(
            tariff if tariff is not None else DEFAULT_TARIFF_24H, dtype=float
        )
        self.max_rate_kw = 7.4

        self.availability = np.zeros((self.num_vehicles, 24), dtype=int)
        for i, v in enumerate(vehicles):
            arr, dep = int(v["arrival"]), int(v["departure"])
            if arr < dep:
                self.availability[i, arr:dep] = 1
            elif arr > dep:
                self.availability[i, arr:24] = 1
                self.availability[i, 0:dep] = 1
