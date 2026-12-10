
# Graph Coloring Solver

**Group 23 | Project Idea 08**

Logic and Artificial Intelligence

## Introduction

This project implements and compares three algorithms for
solving the Graph Colouring Problem:

- Genetic Algorithm (GA)
- Memetic Algorithm (MA)
- Backtracking with DSATUR

The objective is to assign colours to graph vertices so
that no two adjacent vertices have the same colour.

## Features

- Graphical user interface
- Algorithm selection
- Predefined and custom graphs
- Fixed-K colouring
- Minimum-colour search
- Before and after graph visualisation
- Conflict detection
- Execution time measurement
- Automated benchmark experiments
- Statistical analysis and comparison charts
- GA and MA generation fitness history

## Algorithms

### Genetic Algorithm

- Integer chromosome representation
- Random population initialisation
- Conflict-based fitness function
- Tournament selection
- Uniform crossover
- Random mutation
- Elitism

### Memetic Algorithm

- Population-based evolutionary search
- Greedy Partition Crossover
- Mutation
- Tabu Search for local improvement
- Elitism

### Backtracking

- DSATUR vertex ordering
- Recursive search
- Constraint checking and pruning
- Greedy upper and lower bounds
- Optimality verification

## Installation

Python 3.10 or newer is required.

Clone the repository:

```powershell
git clone https://github.com/YoussefX21/Graph-Coloring-Solver.git
cd Graph-Coloring-Solver
```

Install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Run the Application

```powershell
python -m src.main
```

Choose an algorithm, select or enter a graph,
configure the colouring mode and run the solver.

## Benchmark Instances

The algorithms are evaluated on 12 generated graph
instances belonging to three graph families.

| Graph Family | Vertex Counts |
|---|---|
| Cycle | 5, 10, 15, 20 |
| Complete | 5, 10, 15, 20 |
| Planted 3-colourable | 5, 10, 15, 20 |

All algorithms receive the same graph instances.

## Experimental Configuration

| Parameter | Value |
|---|---|
| Population size | 40 |
| Maximum generations per attempt | 100 |
| Mutation rate | 0.1 |
| Crossover rate | 0.8 |
| Tournament size | 3 |
| Elite count | 1 |
| MA local search steps | 10 |
| Backtracking search time limit | 2 seconds |
| Repetitions per setting | 10 |
| GA and MA random seeds | 0-9 |

The full experiment contains 720 runs:
360 fixed-k runs and 360 minimum-colour runs.

Runtime is measured separately from memory tracing.
Peak Python memory is measured once per experimental
setting using a separate replay.

The algorithms use different computational budgets,
which should be considered when interpreting the results.

## Running the Experiments

Quick verification experiment (36 runs):

```powershell
python -m src.experiments.benchmark --quick
```

Full benchmark (720 runs):

```powershell
python -m src.experiments.benchmark
```

Statistical analysis and chart generation:

```powershell
python -m src.experiments.analysis
```

## Experimental Results

### Fixed-K Colouring

| Algorithm | Success Rate | Mean Runtime (ms) |
|---|---:|---:|
| GA | 90.83% | 20.472 |
| MA | 100% | 5.042 |
| Backtracking | 100% | 0.190 |

### Minimum-Colour Search

| Algorithm | Optimal Solution Rate | Proven Optimality | Mean Runtime (ms) |
|---|---:|---:|---:|
| GA | 100% | 16.67% | 54.344 |
| MA | 100% | 16.67% | 577.514 |
| Backtracking | 100% | 100% | 0.902 |

These results apply to the selected benchmark instances
and experimental configurations. They do not establish
universal superiority of any algorithm.

## Results and Visualisations

The complete benchmark results are stored in
`results/benchmark/`.

Statistical summaries and figures are located in
`results/benchmark/analysis/`.

The generated charts cover runtime, memory consumption,
success rate, solution quality, colours used, conflicts
and convergence.

### Runtime and Scalability

![Runtime comparison](results/benchmark/analysis/runtime.png)

### Success Rate

![Success rate](results/benchmark/analysis/success_rate.png)

### Convergence

![Convergence](results/benchmark/analysis/convergence.png)

## Project Structure

```text
src/
    algorithms/
        genetic_algorithm.py
        memetic_algorithm.py
        backtracking.py
    GUI/
    helpers/
    data/
        benchmarks.py
    experiments/
        benchmark.py
        analysis.py
    benchmark_ga.py
    backtracking_gui.py
    main.py

results/
    pilot/
    benchmark/
        analysis/

README.md
requirements.txt
```

## Repository

https://github.com/YoussefX21/Graph-Coloring-Solver
