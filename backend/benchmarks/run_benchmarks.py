import os
from backend.core.grid_model import MicrogridEnvironment
from backend.core.abc_scheduler import ArtificialBeeColony
from backend.benchmarks.scenarios import PRESET_SCENARIOS
from backend.benchmarks.baselines import greedy_asap_schedule, random_valid_schedule


def generate_benchmark_report():
    lines = [
        "# GridPulse Benchmark Comparison Report\n",
        "| Scenario | Method | Total Bill (PKR) | Peak Load (kW) | Transformer Cap (kW) | Cost Savings vs Greedy |",
        "| :--- | :--- | :---: | :---: | :---: | :---: |",
    ]

    for sc in PRESET_SCENARIOS:
        env = MicrogridEnvironment(
            vehicles=sc["vehicles"],
            transformer_limit_kw=sc["transformer_limit_kw"],
            tariff=sc["tariff_24h"],
        )
        greedy = greedy_asap_schedule(env)
        rand = random_valid_schedule(env, samples=3000)
        abc = ArtificialBeeColony(env, colony_size=30, iterations=120, limit=25).solve()

        savings_pct = ((greedy["total_cost"] - abc["total_cost"]) / greedy["total_cost"]) * 100

        lines.append(
            f"| {sc['name']} | Greedy ASAP | PKR {greedy['total_cost']:,.2f} | {greedy['peak_load_kw']} kW | {sc['transformer_limit_kw']} kW | — |"
        )
        lines.append(
            f"| {sc['name']} | Random (3k) | PKR {rand['total_cost']:,.2f} | {rand['peak_load_kw']} kW | {sc['transformer_limit_kw']} kW | {((greedy['total_cost'] - rand['total_cost']) / greedy['total_cost']) * 100:.1f}% |"
        )
        lines.append(
            f"| {sc['name']} | **ABC Swarm** | **PKR {abc['total_cost']:,.2f}** | **{abc['peak_load_kw']} kW** | {sc['transformer_limit_kw']} kW | **{savings_pct:.1f}%** |"
        )

    os.makedirs("results", exist_ok=True)
    report_path = os.path.join("results", "BENCHMARK_REPORT.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Benchmark report saved to {report_path}")


if __name__ == "__main__":
    generate_benchmark_report()