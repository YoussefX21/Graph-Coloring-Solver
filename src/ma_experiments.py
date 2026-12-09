"""Run reproducible fixed-colour experiments for the memetic solver."""

import json
import platform
import tracemalloc
from random import Random
from statistics import mean, median, stdev

from src.algorithms.memetic_algorithm import solve_fixed_k
from src.helpers.fitness import count_conflicts


def make_graph(vertices, seed):
    """Generate a 3-colourable graph containing a triangle."""
    rng = Random(seed)
    edges = {(0, 1), (0, 2), (1, 2)}
    for u in range(vertices):
        for v in range(u + 1, vertices):
            if u % 3 != v % 3 and rng.random() < 0.45:
                edges.add((u, v))
    return sorted(edges)


def summarize(values):
    """Report the requested descriptive statistics for one metric."""
    return {
        "mean": mean(values),
        "median": median(values),
        "standard_deviation": stdev(values),
        "min": min(values),
        "max": max(values),
    }


def main():
    """Print the graph instances, parameters, measurements, and statistics."""
    settings = {
        "population_size": 40, "max_generations": 100, "tournament_size": 3,
        "crossover_rate": 0.8, "mutation_rate": 0.1, "local_steps": 10,
        "elite_count": 1,
    }
    report = {"python": platform.python_version(), "platform": platform.platform(),
              "processor": platform.processor(), "k": 3, "settings": settings,
              "instances": []}
    for vertices in (12, 24, 36):
        edges = make_graph(vertices, seed=vertices)
        runs = []
        for seed in range(10):
            result = solve_fixed_k(vertices, edges, 3, seed=seed, **settings)
            conflicts = count_conflicts(result["coloring"], edges)
            if conflicts != result["conflicts"]:
                raise RuntimeError("The reported conflict count is incorrect.")

            # Measure peak Python allocations separately to avoid slowing the timing run.
            tracemalloc.start()
            try:
                solve_fixed_k(vertices, edges, 3, seed=seed, **settings)
                _, peak_bytes = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            runs.append({
                "seed": seed, "runtime_seconds": result["runtime_seconds"],
                "peak_python_bytes": peak_bytes, "conflicts": conflicts,
                "colors_used": result["colors_used"], "generations": result["generations"],
                "success": conflicts == 0,
            })
        metrics = ("runtime_seconds", "peak_python_bytes", "conflicts",
                   "colors_used", "generations")
        report["instances"].append({
            "vertices": vertices, "graph_seed": vertices, "edges": edges,
            "runs": runs, "success_rate": mean(run["success"] for run in runs),
            "statistics": {metric: summarize([run[metric] for run in runs])
                           for metric in metrics},
        })
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
