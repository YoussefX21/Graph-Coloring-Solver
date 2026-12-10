# Graph Coloring Solver

Group 23, Project Idea 08, 26CSCI05I Logic and Artificial Intelligence

A Python desktop application for exploring graph colouring with Backtracking,
a Genetic Algorithm (GA), and a Memetic Algorithm (MA).

## Setup

Use Python 3.10 or newer. Open the repository folder in VS Code and install
the dependencies from that folder:

```powershell
python -m pip install -r requirements.txt
```

## Run the application

```powershell
python -m src.main
```

Choose an algorithm from the launcher. Select an example graph or enter the
vertex count and one edge per line. Fixed-colour mode uses the requested
maximum number of colours. Minimum-colour mode searches for a colouring
that uses fewer colours.

## Run the GA benchmark

```powershell
python benchmark_ga.py
```

The initial benchmark runs the GA on a five-vertex cycle with a colour limit
of 3 using seeds 0–9. It writes `ga_pentagon_results.csv` and prints the
success rate, runtime statistics, and mean peak Python memory.
