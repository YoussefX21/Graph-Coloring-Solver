
import argparse
import csv
import gc
import json
import tracemalloc

from pathlib import Path
from time import perf_counter

from src.algorithms import genetic_algorithm as ga
from src.algorithms import memetic_algorithm as ma
from src.algorithms import backtracking as bt
from src.data.benchmarks import make_instances


ALGORITHMS = ("GA", "MA", "Backtracking")
MODES = ("fixed_k", "minimum_k")

POPULATION_SIZE = 40
MAX_GENERATIONS = 100
MUTATION_RATE = 0.1
LOCAL_STEPS = 10
TIME_LIMIT = 2.0

ROOT = Path(__file__).resolve().parents[2]


def run_algorithm(algorithm, mode, n, edges, k, seed):

    settings = {
        "population_size": POPULATION_SIZE,
        "max_generations": MAX_GENERATIONS,
        "mutation_rate": MUTATION_RATE,
        "seed": seed
    }

    if algorithm == "GA":
        if mode == "fixed_k":
            return ga.solve_fixed_k(
                n, edges, k, **settings
            )

        return ga.solve_minimum_colors(
            n, edges, **settings
        )

    if algorithm == "MA":

        settings["local_steps"] = LOCAL_STEPS

        if mode == "fixed_k":
            return ma.solve_fixed_k(
                n, edges, k, **settings
            )

        return ma.solve_minimum_colors(
            n, edges, **settings
        )

    adjacency = {v: [] for v in range(n)}

    for u, v in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)

    if mode == "fixed_k":

        coloring, possible, timed_out = bt.FixedKColoring(
            adjacency, k, TIME_LIMIT
        )

        return {
            "coloring": [
                coloring[v] - 1 for v in range(n)
            ] if possible else None,

            "status": (
                "solved" if possible else
                "timeout" if timed_out else
                "infeasible"
            )
        }

    coloring, colors_used, proven = bt.BacktrackingColoring(
        adjacency, TIME_LIMIT
    )

    return {
        "coloring": [
            coloring[v] - 1 for v in range(n)
        ],
        "status": (
            "proven_minimum" if proven else "best_found"
        ),
        "minimum_proven": proven
    }


def validate_result(coloring, n, edges, k):

    if coloring is None:
        return None, None, False

    if len(coloring) != n:
        raise ValueError("Incorrect coloring length")

    if any(
        not isinstance(c, int) or c < 0
        for c in coloring
    ):
        raise ValueError("Invalid color value")

    if k is not None and any(c >= k for c in coloring):
        raise ValueError("Color exceeds the palette")

    conflicts = sum(
        coloring[u] == coloring[v]
        for u, v in edges
    )

    colors_used = len(set(coloring))

    return conflicts, colors_used, conflicts == 0


def save_csv(path, rows):

    if not rows:
        return

    with open(path, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file, fieldnames=list(rows[0].keys())
        )

        writer.writeheader()
        writer.writerows(rows)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--runs", type=int, default=10)

    args = parser.parse_args()

    if args.runs < 1:
        parser.error("Runs must be positive")

    instances = make_instances()

    if args.quick:
        instances = instances[:3]
        repetitions = 2
        output = ROOT / "results" / "pilot"
    else:
        repetitions = args.runs
        output = ROOT / "results" / "benchmark"

    output.mkdir(parents=True, exist_ok=True)

    results = []
    convergence = []

    total = (
        len(instances)
        * len(ALGORITHMS)
        * len(MODES)
        * repetitions
    )

    for graph in instances:

        n = graph["vertices"]
        edges = graph["edges"]
        optimum = graph["chromatic_number"]

        for mode in MODES:

            k = optimum if mode == "fixed_k" else None

            for algorithm in ALGORITHMS:

                for seed in range(repetitions):

                    gc.collect()

                    start = perf_counter()

                    result = run_algorithm(
                        algorithm, mode, n, edges, k, seed
                    )

                    elapsed = (perf_counter() - start) * 1000

                    conflicts, colors_used, valid = validate_result(
                        result["coloring"], n, edges, k
                    )

                    optimal = valid and colors_used == optimum

                    proven = (
                        mode == "minimum_k"
                        and result.get(
                            "minimum_proven",
                            result["status"] == "proven_minimum"
                        )
                    )

                    if valid and colors_used < optimum:
                        raise ValueError("Incorrect known optimum")

                    if proven and not optimal:
                        raise ValueError("Incorrect optimality claim")

                    memory = None

                    if seed == 0:

                        gc.collect()
                        tracemalloc.start()

                        try:
                            replay = run_algorithm(
                                algorithm, mode, n,
                                edges, k, seed
                            )

                            _, peak = tracemalloc.get_traced_memory()
                            memory = peak / 1_000_000

                        finally:
                            tracemalloc.stop()

                    results.append({
                        "algorithm": algorithm,
                        "graph": graph["graph"],
                        "family": graph["family"],
                        "vertices": n,
                        "edges": len(edges),
                        "mode": mode,
                        "target_k": k,
                        "known_chromatic_number": optimum,
                        "repetition": seed,
                        "seed": seed if algorithm != "Backtracking" else None,
                        "runtime_ms": elapsed,
                        "peak_python_memory_mb": memory,
                        "colors_used": colors_used,
                        "conflicts": conflicts,
                        "valid": int(valid),
                        "optimal": int(optimal),
                        "proven_minimum": int(proven),
                        "generations": result.get("generations"),
                        "status": result["status"]
                    })

                    if mode == "fixed_k":

                        for entry in result.get("fitness_history", []):

                            convergence.append({
                                "algorithm": algorithm,
                                "graph": graph["graph"],
                                "seed": seed,
                                "k": k,
                                "generation": entry["generation"],
                                "best": entry["best"],
                                "average": entry["average"]
                            })

                    print(
                        f"[{len(results)}/{total}] "
                        f"{algorithm} | {graph['graph']} | "
                        f"{mode} | Run {seed + 1} | "
                        f"{elapsed:.3f} ms | Valid: {valid}"
                    )

                save_csv(output / "results.csv", results)

                save_csv(
                    output / "convergence.csv",
                    convergence
                )

    environment = {
        "population_size": POPULATION_SIZE,
        "max_generations_per_attempt": MAX_GENERATIONS,
        "mutation_rate": MUTATION_RATE,
        "crossover_rate": 0.8,
        "tournament_size": 3,
        "elite_count": 1,
        "local_steps": LOCAL_STEPS,
        "backtracking_time_limit_seconds": TIME_LIMIT,
        "repetitions": repetitions,
        "memory_samples_per_setting": 1,
        "total_runs": len(results)
    }

    with open(
        output / "environment.json", "w", encoding="utf-8"
    ) as file:
        json.dump(environment, file, indent=4)

    with open(
        output / "instances.json", "w", encoding="utf-8"
    ) as file:
        json.dump(instances, file, indent=4)

    print(f"Benchmark completed: {len(results)} runs")
    print(f"Results saved in: {output}")


if __name__ == "__main__":
    main()
