
import csv

from pathlib import Path
from collections import defaultdict
from statistics import mean, median, stdev

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[2]

RESULTS = ROOT / "results" / "benchmark"
OUTPUT = RESULTS / "analysis"

ALGORITHMS = ("GA", "MA", "Backtracking")
MODES = ("fixed_k", "minimum_k")

COLORS = {
    "GA": "#2563EB",
    "MA": "#16A34A",
    "Backtracking": "#EA580C"
}


def read_csv(path):

    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def get_values(rows, key):

    return [
        float(row[key])
        for row in rows
        if row[key] != ""
    ]


def average(rows, key):

    values = get_values(rows, key)

    return mean(values) if values else None


def create_summary(rows):

    groups = defaultdict(list)

    for row in rows:

        key = (
            row["mode"],
            row["family"],
            row["graph"],
            int(row["vertices"]),
            row["algorithm"]
        )

        groups[key].append(row)

    summary = []

    for key, runs in sorted(groups.items()):

        mode, family, graph, vertices, algorithm = key

        times = get_values(runs, "runtime_ms")

        valid_runs = [
            row for row in runs
            if row["valid"] == "1"
        ]

        summary.append({
            "mode": mode,
            "family": family,
            "graph": graph,
            "vertices": vertices,
            "edges": int(runs[0]["edges"]),
            "algorithm": algorithm,
            "runs": len(runs),

            "known_chromatic_number":
                int(runs[0]["known_chromatic_number"]),

            "mean_runtime_ms": mean(times),

            "std_runtime_ms":
                stdev(times) if len(times) > 1 else 0,

            "median_runtime_ms": median(times),
            "best_runtime_ms": min(times),
            "worst_runtime_ms": max(times),

            "peak_python_memory_mb":
                average(runs, "peak_python_memory_mb"),

            "memory_samples":
                len(get_values(runs, "peak_python_memory_mb")),

            "success_rate_pct":
                100 * len(valid_runs) / len(runs),

            "optimal_rate_pct":
                100 * average(runs, "optimal"),

            "proven_minimum_rate_pct":
                100 * average(runs, "proven_minimum"),

            "mean_conflicts":
                average(runs, "conflicts"),

            "mean_colors_valid":
                average(valid_runs, "colors_used"),

            "mean_generations":
                average(runs, "generations")
        })

    return summary


def save_summary(summary):

    with open(
        OUTPUT / "summary.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(summary[0].keys())
        )

        writer.writeheader()
        writer.writerows(summary)


def plot_metric(summary, metric, title, ylabel, filename):

    families = sorted({
        row["family"] for row in summary
    })

    fig, axes = plt.subplots(
        2, len(families),
        figsize=(15, 8),
        squeeze=False
    )

    for i, mode in enumerate(MODES):

        for j, family in enumerate(families):

            ax = axes[i][j]

            for algorithm in ALGORITHMS:

                data = sorted(
                    [
                        row for row in summary
                        if row["mode"] == mode
                        and row["family"] == family
                        and row["algorithm"] == algorithm
                        and row[metric] is not None
                    ],
                    key=lambda row: row["vertices"]
                )

                x = [row["vertices"] for row in data]
                y = [row[metric] for row in data]

                ax.plot(
                    x, y,
                    marker="o",
                    linewidth=2,
                    label=algorithm,
                    color=COLORS[algorithm]
                )

            mode_name = (
                "Fixed K"
                if mode == "fixed_k"
                else "Minimum Colours"
            )

            ax.set_title(f"{family} - {mode_name}")
            ax.set_xlabel("Number of vertices")
            ax.set_ylabel(ylabel)
            ax.set_xticks(sorted({
                row["vertices"] for row in summary
            }))

            ax.grid(alpha=0.3)

            if metric.endswith("_pct"):
                ax.set_ylim(-5, 105)

            if metric == "mean_runtime_ms":
                ax.set_yscale("log")

    handles, labels = axes[0][0].get_legend_handles_labels()

    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.93),
        ncol=3
    )

    fig.suptitle(title, fontsize=17, fontweight="bold")

    fig.tight_layout(rect=(0, 0, 1, 0.87))

    fig.savefig(OUTPUT / filename, dpi=200)
    plt.close(fig)


def plot_convergence(rows):

    graphs = ("Cycle_20", "Complete_20", "Planted3_20")

    fig, axes = plt.subplots(
        1, 3, figsize=(16, 5)
    )

    for ax, graph in zip(axes, graphs):

        for algorithm in ("GA", "MA"):

            data = sorted(
                [
                    row for row in rows
                    if row["graph"] == graph
                    and row["algorithm"] == algorithm
                    and row["seed"] == "0"
                ],
                key=lambda row: int(row["generation"])
            )

            if not data:
                continue

            generations = [
                int(row["generation"]) for row in data
            ]

            best = [
                float(row["best"]) for row in data
            ]

            average_fitness = [
                float(row["average"]) for row in data
            ]

            ax.plot(
                generations, best,
                color=COLORS[algorithm],
                marker=".",
                label=f"{algorithm} Best"
            )

            ax.plot(
                generations, average_fitness,
                color=COLORS[algorithm],
                linestyle="--",
                marker=".",
                label=f"{algorithm} Average"
            )

        ax.set_title(graph)
        ax.set_xlabel("Generation")
        ax.set_ylabel("Conflicts")
        ax.grid(alpha=0.3)

        ax.legend()

    fig.suptitle(
        "GA and MA Convergence - Seed 0",
        fontsize=16,
        fontweight="bold"
    )

    fig.tight_layout()

    fig.savefig(
        OUTPUT / "convergence.png",
        dpi=200
    )

    plt.close(fig)


def print_overall_results(rows):

    for mode in MODES:

        print(f"\nMode: {mode}")

        for algorithm in ALGORITHMS:

            data = [
                row for row in rows
                if row["algorithm"] == algorithm
                and row["mode"] == mode
            ]

            valid = sum(
                int(row["valid"]) for row in data
            )

            optimal = sum(
                int(row["optimal"]) for row in data
            )

            print(f"\nAlgorithm: {algorithm}")
            print(f"Total runs: {len(data)}")
            print(f"Valid runs: {valid}")

            print(
                f"Success rate: "
                f"{100 * valid / len(data):.2f}%"
            )

            print(
                f"Optimal solution rate: "
                f"{100 * optimal / len(data):.2f}%"
            )

            print(
                f"Mean runtime: "
                f'{average(data, "runtime_ms"):.4f} ms'
            )


def main():

    OUTPUT.mkdir(parents=True, exist_ok=True)

    results = read_csv(RESULTS / "results.csv")

    convergence = read_csv(
        RESULTS / "convergence.csv"
    )

    if len(results) != 720:
        raise ValueError("Expected 720 benchmark runs")

    keys = {
        (
            row["algorithm"],
            row["graph"],
            row["mode"],
            row["repetition"]
        )
        for row in results
    }

    if len(keys) != len(results):
        raise ValueError("Duplicate benchmark runs")

    summary = create_summary(results)

    if len(summary) != 72:
        raise ValueError("Expected 72 benchmark settings")

    if any(row["runs"] != 10 for row in summary):
        raise ValueError("Expected 10 runs per setting")

    save_summary(summary)

    plot_metric(
        summary,
        "mean_runtime_ms",
        "Mean Runtime and Scalability",
        "Runtime (ms, log scale)",
        "runtime.png"
    )

    plot_metric(
        summary,
        "peak_python_memory_mb",
        "Peak Python Memory Allocation",
        "Memory (MB)",
        "memory.png"
    )

    plot_metric(
        summary,
        "success_rate_pct",
        "Success Rate Comparison",
        "Success rate (%)",
        "success_rate.png"
    )

    plot_metric(
        summary,
        "optimal_rate_pct",
        "Optimal Solution Rate Comparison",
        "Optimal solutions (%)",
        "solution_quality.png"
    )

    plot_metric(
        summary,
        "mean_colors_valid",
        "Mean Colours Used in Valid Solutions",
        "Number of colours",
        "colors_used.png"
    )

    plot_metric(
        summary,
        "mean_conflicts",
        "Mean Conflicts in Returned Colourings",
        "Number of conflicts",
        "conflicts.png"
    )

    plot_convergence(convergence)

    print_overall_results(results)

    print(f"\nAnalysed {len(results)} runs.")
    print(f"Generated {len(summary)} summary rows.")
    print(f"Analysis saved to: {OUTPUT}")


if __name__ == "__main__":
    main()
