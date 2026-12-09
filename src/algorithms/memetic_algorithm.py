from random import Random
from time import perf_counter

from src.helpers.fitness import count_conflicts
from src.helpers.graph_utils import validate_graph


def gpx(parent_a, parent_b, k, rng):
    """Alternate between parents, copying their largest unused colour class."""
    child = [-1] * len(parent_a)
    for child_color in range(k):
        parent = parent_a if child_color % 2 == 0 else parent_b
        groups = [[] for _ in range(k)]
        for vertex, color in enumerate(parent):
            if child[vertex] == -1:
                groups[color].append(vertex)
        for vertex in max(groups, key=len):
            child[vertex] = child_color

    for vertex, color in enumerate(child):
        if color == -1:
            child[vertex] = rng.randrange(k)
    return child


def tabu_search(coloring, edges, neighbors, k, steps, rng):
    """Try single-vertex recolourings and return the best colouring visited."""
    best = coloring.copy()
    current_conflicts = count_conflicts(coloring, edges)
    best_conflicts = current_conflicts
    tabu_until = [[0] * k for _ in coloring]

    for step in range(steps):
        if current_conflicts == 0:
            break

        best_move = None
        move_conflicts = len(edges) + 1
        conflicting_vertices = 0
        for vertex, adjacent in enumerate(neighbors):
            old_color = coloring[vertex]
            counts = [0] * k
            for neighbor in adjacent:
                counts[coloring[neighbor]] += 1
            if counts[old_color] == 0:
                continue
            conflicting_vertices += 1

            for new_color in range(k):
                if new_color == old_color:
                    continue
                conflicts = current_conflicts - counts[old_color] + counts[new_color]
                # A tabu move is allowed if it improves the best result so far.
                if step < tabu_until[vertex][new_color] and conflicts >= best_conflicts:
                    continue
                if conflicts < move_conflicts:
                    best_move = (vertex, new_color)
                    move_conflicts = conflicts

        if best_move is None:
            continue
        vertex, new_color = best_move
        old_color = coloring[vertex]
        tabu_until[vertex][old_color] = step + 1 + rng.randrange(10) + int(
            0.6 * conflicting_vertices
        )
        coloring[vertex] = new_color
        current_conflicts = move_conflicts
        if current_conflicts < best_conflicts:
            best = coloring.copy()
            best_conflicts = current_conflicts
    return best


def solve_fixed_k(
    num_vertices: int,
    edges: list[tuple[int, int]],
    k: int,
    *,
    population_size: int = 40,
    max_generations: int = 100,
    tournament_size: int = 3,
    crossover_rate: float = 0.8,
    mutation_rate: float = 0.1,
    local_steps: int = 10,
    elite_count: int = 1,
    seed: int | None = None,
    progress=None,
) -> dict:
    start = perf_counter()
    if not validate_graph(range(num_vertices), edges):
        raise ValueError("Enter a valid graph with vertices numbered from 0.")
    if k < 1 or max_generations < 0 or local_steps < 0:
        raise ValueError("Use at least one colour and nonnegative search limits.")
    if not 1 <= tournament_size <= population_size:
        raise ValueError("Tournament size must be between 1 and the population size.")
    if not 0 <= elite_count <= population_size:
        raise ValueError("Elite count must be between 0 and the population size.")
    if not (0 <= crossover_rate <= 1 and 0 <= mutation_rate <= 1):
        raise ValueError("Crossover and mutation rates must be between 0 and 1.")

    # A graph with n vertices never needs more than n colours.
    k = min(k, num_vertices)
    neighbors = [[] for _ in range(num_vertices)]
    for u, v in edges:
        neighbors[u].append(v)
        neighbors[v].append(u)

    rng = Random(seed)
    population = []
    for _ in range(population_size):
        coloring = [rng.randrange(k) for _ in range(num_vertices)]
        population.append(tabu_search(coloring, edges, neighbors, k, local_steps, rng))

    best = None
    best_conflicts = len(edges) + 1
    fitness_history = []
    for generation in range(max_generations + 1):
        scores = [count_conflicts(candidate, edges) for candidate in population]
        ranked = sorted(range(population_size), key=scores.__getitem__)
        best_index = ranked[0]
        fitness_history.append({
            "k": k,
            "generation": generation,
            "best": scores[best_index],
            "average": sum(scores) / population_size,
        })
        if scores[best_index] < best_conflicts:
            best = population[best_index].copy()
            best_conflicts = scores[best_index]

        if progress is not None:
            progress(fitness_history[-1])
        if best_conflicts == 0 or generation == max_generations:
            return {
                "coloring": best,
                "conflicts": best_conflicts,
                "colors_used": len(set(best)),
                "generations": generation,
                "runtime_seconds": perf_counter() - start,
                "status": "solved" if best_conflicts == 0 else "generation_limit",
                "fitness_history": fitness_history,
            }

        next_population = [population[index] for index in ranked[:elite_count]]
        while len(next_population) < population_size:
            parents = []
            for _ in range(2):
                candidates = rng.sample(range(population_size), tournament_size)
                winner = min(candidates, key=scores.__getitem__)
                parents.append(population[winner])

            child = parents[0].copy()
            if rng.random() < crossover_rate:
                child = gpx(parents[0], parents[1], k, rng)
            if k > 1:
                for vertex, color in enumerate(child):
                    if rng.random() < mutation_rate:
                        replacement = rng.randrange(k - 1)
                        if replacement >= color:
                            replacement += 1
                        child[vertex] = replacement
            next_population.append(tabu_search(child, edges, neighbors, k, local_steps, rng))
        population = next_population


def solve_minimum_colors(num_vertices, edges, **options):
    """Return the best colouring found within the search budget."""
    start = perf_counter()
    result = solve_fixed_k(num_vertices, edges, num_vertices, **options)
    if result["conflicts"]:
        result.update(
            coloring=list(range(num_vertices)),
            colors_used=num_vertices,
            conflicts=0,
            status="solved",
        )
    result["minimum_proven"] = True
    while result["colors_used"] > 1:
        candidate = solve_fixed_k(
            num_vertices, edges, result["colors_used"] - 1, **options
        )
        result["generations"] += candidate["generations"]
        result["fitness_history"].extend(candidate["fitness_history"])
        if candidate["conflicts"]:
            result["minimum_proven"] = result["colors_used"] == 2 and bool(edges)
            break
        result.update(
            coloring=candidate["coloring"],
            colors_used=candidate["colors_used"],
        )
    result["runtime_seconds"] = perf_counter() - start
    return result
