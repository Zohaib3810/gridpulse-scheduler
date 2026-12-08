
import numpy as np

DEFAULT_TARIFF_24H = [
    0.08, 0.07, 0.07, 0.07, 0.08, 0.10,
    0.14, 0.16, 0.15, 0.13, 0.12, 0.12,
    0.13, 0.14, 0.16, 0.20, 0.28, 0.34,
    0.35, 0.32, 0.26, 0.18, 0.12, 0.09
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
