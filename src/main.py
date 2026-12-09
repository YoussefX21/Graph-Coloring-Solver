import tkinter as tk

from src.algorithms.memetic_algorithm import solve_fixed_k, solve_minimum_colors
from src.GUI.ga_view import GAView


class MAView(GAView):
    algorithm_name = "MA"
    show_history = True
    fixed_solver = staticmethod(solve_fixed_k)
    minimum_solver = staticmethod(solve_minimum_colors)
    settings = (
        ("population_size", "Population size", 40),
        ("crossover_rate", "Crossover rate", 0.8),
        ("mutation_rate", "Mutation rate", 0.1),
        ("max_generations", "Max generations", 100),
        ("local_steps", "Tabu steps", 10),
    )


def main():
    root = tk.Tk()
    root.title("Graph Colouring | Memetic Algorithm")
    root.geometry("820x600")
    MAView(root).pack(fill="both", expand=True)
    root.mainloop()


if __name__ == "__main__":
    main()
