import matplotlib.pyplot as plt
from backend.core.grid_model import MicrogridEnvironment
from backend.core.abc_scheduler import ArtificialBeeColony


def run_tuning():
    fleet = [
        {"id": "EV-1", "arrival": 18, "departure": 7, "required_kwh": 22},
        {"id": "EV-2", "arrival": 17, "departure": 6, "required_kwh": 28},
        {"id": "EV-3", "arrival": 19, "departure": 8, "required_kwh": 18},
        {"id": "EV-4", "arrival": 18, "departure": 7, "required_kwh": 24},
    ]
    env = MicrogridEnvironment(fleet, transformer_limit_kw=15.0)

    plt.figure(figsize=(8, 4.5))
    for lim in [5, 25, 60]:
        solver = ArtificialBeeColony(env, colony_size=30, iterations=120, limit=lim)
        res = solver.solve()
        plt.plot(res["convergence_history"], label=f"Abandonment limit = {lim}")

    plt.title("ABC EV Charging Cost Convergence Across Abandonment Limits")
    plt.xlabel("Iteration")
    plt.ylabel("Best Objective Score (PKR + Penalties)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig("results/convergence_curve.png", dpi=150)
    print("Saved results/convergence_curve.png")


if __name__ == "__main__":
    run_tuning()
