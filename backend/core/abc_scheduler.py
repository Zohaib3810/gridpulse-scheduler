import numpy as np
from .grid_model import (
    OVERLOAD_PENALTY_PKR_PER_KW2,
    UNMET_ENERGY_PENALTY_PKR_PER_KWH,
    MicrogridEnvironment,
)


class ArtificialBeeColony:
    def __init__(
        self,
        env: MicrogridEnvironment,
        colony_size: int = 30,
        iterations: int = 120,
        limit: int = 25,
    ):
        self.env = env
        self.n_employed = max(2, colony_size // 2)
        self.n_onlooker = max(2, colony_size // 2)
        self.iterations = iterations
        self.limit = limit

    def _repair_schedule(self, schedule: np.ndarray) -> np.ndarray:
        repaired = np.clip(schedule * self.env.availability, 0.0, self.env.max_rate_kw)

        for i, v in enumerate(self.env.vehicles):
            target_kwh = float(v["required_kwh"])
            active_hours = np.where(self.env.availability[i] == 1)[0]
            if len(active_hours) == 0:
                continue

            for _ in range(6):
                current_kwh = float(np.sum(repaired[i, active_hours]))
                diff = target_kwh - current_kwh
                if abs(diff) < 1e-4:
                    break
                if diff > 0:
                    headroom = self.env.max_rate_kw - repaired[i, active_hours]
                    total_headroom = float(np.sum(headroom))
                    if total_headroom <= 1e-6:
                        break
                    repaired[i, active_hours] += diff * (headroom / total_headroom)
                else:
                    reducible = repaired[i, active_hours]
                    total_reducible = float(np.sum(reducible))
                    if total_reducible <= 1e-6:
                        break
                    repaired[i, active_hours] += diff * (reducible / total_reducible)
                repaired[i, active_hours] = np.clip(
                    repaired[i, active_hours], 0.0, self.env.max_rate_kw
                )

        return repaired

    def _random_food_source(self) -> np.ndarray:
        raw = np.random.uniform(
            0.0, self.env.max_rate_kw, size=(self.env.num_vehicles, 24)
        )
        return self._repair_schedule(raw)

    def evaluate(self, schedule: np.ndarray) -> tuple[float, float, float, float]:
        hourly_load = np.sum(schedule, axis=0)
        energy_cost = float(np.sum(hourly_load * self.env.tariff))

        overloads = np.maximum(0.0, hourly_load - self.env.transformer_limit)
        overload_penalty = float(
            np.sum(overloads**2) * OVERLOAD_PENALTY_PKR_PER_KW2
        )

        unmet_kwh = sum(
            max(0.0, float(v["required_kwh"]) - float(np.sum(schedule[i])))
            for i, v in enumerate(self.env.vehicles)
        )
        total_objective = (
            energy_cost + overload_penalty + unmet_kwh * UNMET_ENERGY_PENALTY_PKR_PER_KWH
        )
        return total_objective, energy_cost, float(np.max(hourly_load)), unmet_kwh

    def _mutate_neighbor(self, foods: np.ndarray, idx: int) -> np.ndarray:
        cand = foods[idx].copy()
        if self.env.num_vehicles == 0:
            return cand
        v_idx = np.random.randint(0, self.env.num_vehicles)
        partner = np.random.choice([j for j in range(self.n_employed) if j != idx])
        phi = np.random.uniform(-1.0, 1.0, size=24)
        cand[v_idx] = cand[v_idx] + phi * (cand[v_idx] - foods[partner, v_idx])
        return self._repair_schedule(cand)

    def solve(self) -> dict:
        foods = np.array([self._random_food_source() for _ in range(self.n_employed)])
        objectives = np.array([self.evaluate(f)[0] for f in foods])
        trials = np.zeros(self.n_employed, dtype=int)

        best_idx = int(np.argmin(objectives))
        best_food = foods[best_idx].copy()
        best_obj = float(objectives[best_idx])
        history = []

        for _ in range(self.iterations):
            for i in range(self.n_employed):
                cand = self._mutate_neighbor(foods, i)
                cand_obj = self.evaluate(cand)[0]
                if cand_obj < objectives[i]:
                    foods[i], objectives[i], trials[i] = cand, cand_obj, 0
                else:
                    trials[i] += 1

            fitness_vals = 1.0 / (1.0 + objectives)
            probs = fitness_vals / np.sum(fitness_vals)
            for _ in range(self.n_onlooker):
                chosen = int(np.random.choice(self.n_employed, p=probs))
                cand = self._mutate_neighbor(foods, chosen)
                cand_obj = self.evaluate(cand)[0]
                if cand_obj < objectives[chosen]:
                    foods[chosen], objectives[chosen], trials[chosen] = (
                        cand,
                        cand_obj,
                        0,
                    )
                else:
                    trials[chosen] += 1

            for i in range(self.n_employed):
                if trials[i] >= self.limit:
                    foods[i] = self._random_food_source()
                    objectives[i] = self.evaluate(foods[i])[0]
                    trials[i] = 0

            curr_best = int(np.argmin(objectives))
            if objectives[curr_best] < best_obj:
                best_obj = float(objectives[curr_best])
                best_food = foods[curr_best].copy()

            history.append(round(best_obj, 4))

        _, pure_cost, peak_kw, unmet = self.evaluate(best_food)
        return {
            "status": "success",
            "total_cost": round(pure_cost, 2),
            "objective_score": round(best_obj, 4),
            "peak_load_kw": round(peak_kw, 2),
            "unmet_energy_kwh": round(unmet, 2),
            "hourly_load_kw": np.sum(best_food, axis=0).round(2).tolist(),
            "schedule_matrix": best_food.round(2).tolist(),
            "convergence_history": history,
        }
