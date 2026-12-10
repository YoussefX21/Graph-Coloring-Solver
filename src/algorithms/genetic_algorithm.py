
from random import Random
from time import perf_counter

from src.helpers.fitness import count_conflicts
from src.helpers.graph_utils import validate_graph

def create_individual(num_vertices: int , k : int , rng : Random) -> list[int]: 
    return [rng.randrange(k) for _ in  range(num_vertices)]


def create_population(population_size : int , num_vertices : int , k : int , rng : Random) -> list[list[int]]:
    return [create_individual(num_vertices , k ,rng) for _ in range(population_size)]



def tournament_select(population : list[list[int]] , scores : list[int] , tournament_size : int , rng : Random) -> list[int] :
    sampled_indices = rng.sample(range(len(population)) , tournament_size)
    winner_index = min(sampled_indices , key=scores.__getitem__)
    return population[winner_index].copy()


def uniform_crossover(parent_a : list[int] , parent_b : list[int] , rng :Random)-> list[int]:
    return[rng.choice((color_a , color_b)) for color_a , color_b in zip(parent_a , parent_b , strict = True)]


def mutate(individual : list[int] , k: int  ,mutation_rate : float , rng : Random)-> list[int]:
    mutated = individual.copy()
    if k == 1: 
        return mutated 
    for vertex , current_color in enumerate(mutated):
        if rng.random() < mutation_rate:
            new_color = rng.randrange(k-1)
            if new_color >= current_color:
                new_color += 1
            mutated[vertex] = new_color

    return mutated 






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
    seed: int | None = None,
) -> dict:
   
    start = perf_counter()

    if not validate_graph(range(num_vertices), edges):
        raise ValueError("Enter a valid graph with vertices numbered from 0.")
    if k < 1 or max_generations < 0:
        raise ValueError("Use at least one colour and a nonnegative generation limit.")
    if not 1 <= tournament_size <= population_size:
        raise ValueError("Tournament size must be between 1 and the population size.")
    if not (0 <= crossover_rate <= 1 and 0 <= mutation_rate <= 1):
        raise ValueError("Crossover and mutation rates must be between 0 and 1.")

    rng = Random(seed)
    population = create_population(population_size, num_vertices, k, rng)

    fitness_history = [] 

    for generation in range(max_generations + 1):
        scores = [count_conflicts(candidate, edges) for candidate in population]
        best_index = min(range(len(population)), key=scores.__getitem__)
        best = population[best_index]
        conflicts = scores[best_index]

        fitness_history.append({
            "k": k,
            "generation": generation,
            "best": conflicts,
            "average": sum(scores) / population_size
        })

        if conflicts == 0 or generation == max_generations:
            return {
                "coloring": best.copy(),
                "conflicts": conflicts,
                "colors_used": len(set(best)),
                "generations": generation,
                "runtime_seconds": perf_counter() - start,
                "status": "solved" if conflicts == 0 else "generation_limit",
            }

       
        next_population = [best.copy()]

        while len(next_population) < population_size:
            parent_a = tournament_select(population, scores, tournament_size, rng)
            child = parent_a

            if rng.random() < crossover_rate:
                parent_b = tournament_select(population, scores, tournament_size, rng)
                child = uniform_crossover(parent_a, parent_b, rng)

            next_population.append(mutate(child, k, mutation_rate, rng))

        population = next_population


def solve_minimum_colors(
    num_vertices: int,
    edges: list[tuple[int, int]],
    *,
    population_size: int = 40,
    max_generations: int = 100,
    mutation_rate: float = 0.1,
    seed: int | None = None,
) -> dict:
    
    start = perf_counter()

    if not validate_graph(range(num_vertices), edges):
        raise ValueError("Enter a valid graph with vertices numbered from 0.")
    if max_generations < 0:
        raise ValueError("Generation limit must be zero or higher.")
    if population_size < 3:
        raise ValueError("Population size must be at least 3.")
    if not 0 <= mutation_rate <= 1:
        raise ValueError("Mutation rate must be between 0 and 1.")

    # Give each vertex the first colour its already-coloured neighbours allow.
    neighbours = [[] for _ in range(num_vertices)]
    for u, v in edges:
        neighbours[u].append(v)
        neighbours[v].append(u)

    best_coloring = [-1] * num_vertices
    for vertex, adjacent in enumerate(neighbours):
        used = {best_coloring[other] for other in adjacent}
        color = 0
        while color in used:
            color += 1
        best_coloring[vertex] = color

    colors_used = len(set(best_coloring))
    lower_bound = 2 if edges else 1
    total_generations = 0

    while colors_used > lower_bound:
        trial = solve_fixed_k(
            num_vertices,
            edges,
            colors_used - 1,
            population_size=population_size,
            max_generations=max_generations,
            mutation_rate=mutation_rate,
            seed=seed,
        )
        total_generations += trial["generations"]

        if trial["conflicts"] > 0:
            break

        best_coloring = trial["coloring"]
        colors_used = trial["colors_used"]

    return {
        "coloring": best.copy(),
        "conflicts": conflicts,
        "colors_used": len(set(best)),
        "generations": generation,
        "runtime_seconds": perf_counter() - start,
        "status": "solved" if conflicts == 0 else "generation_limit",
        "fitness_history": fitness_history,
    }