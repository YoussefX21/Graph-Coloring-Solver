import csv
import tracemalloc
from statistics import mean, stdev
from time import perf_counter

from src.algorithms.genetic_algorithm import solve_fixed_k


def main():
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)]
    settings = {
        "population_size": 40,
        "max_generations": 100,
        "tournament_size": 3,
        "crossover_rate": 0.8,
        "mutation_rate": 0.1,
    }
    rows = []

    for seed in range(10):
        start = perf_counter()
        result = solve_fixed_k(5, edges, 3, seed=seed, **settings)
        runtime_ms = (perf_counter() - start) * 1000

        tracemalloc.start()
        try:
            replay = solve_fixed_k(5, edges, 3, seed=seed, **settings)
            _, peak_bytes = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()

        coloring = result["coloring"]
        if coloring != replay["coloring"]:
            raise RuntimeError(f"Seed {seed} returned a different colouring on replay.")

        conflicts = sum(coloring[u] == coloring[v] for u, v in edges)
        valid = (
            len(coloring) == 5
            and all(0 <= color < 3 for color in coloring)
            and conflicts == 0
        )

        rows.append({
            "graph": "C5",
            "k": 3,
            "seed": seed,
            "runtime_ms": runtime_ms,
            "peak_python_memory_mb": peak_bytes / 1_000_000,
            "colors_used": len(set(coloring)),
            "conflicts": conflicts,
            "generations": result["generations"],
            "status": result["status"],
            "success": int(valid),
        })

    with open("ga_pentagon_results.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    times = [row["runtime_ms"] for row in rows]
    successes = sum(row["success"] for row in rows)

    print("Saved ga_pentagon_results.csv")
    print(f"Successful runs: {successes}/{len(rows)}")
    print(f"Success rate: {100 * successes / len(rows):.1f}%")
    print(f"Mean runtime: {mean(times):.4f} ms")
    print(f"Runtime standard deviation: {stdev(times):.4f} ms")
    print(f"Mean peak Python memory: "
          f"{mean(row['peak_python_memory_mb'] for row in rows):.6f} MB")


if __name__ == "__main__":
    main()