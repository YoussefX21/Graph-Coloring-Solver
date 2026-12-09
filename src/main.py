<<<<<<< HEAD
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
=======
import subprocess
import sys
import tkinter as tk
from importlib.util import find_spec
from pathlib import Path
from tkinter import messagebox

import customtkinter as ctk


PROJECT_ROOT = Path(__file__).resolve().parents[1]

ALGORITHMS = (
    ("Genetic Algorithm", "src.GUI.ga_view"),
    ("Memetic Algorithm", "src.GUI.ma_view"),
    ("Backtracking", "src.backtracking_gui"),
)


def open_algorithm(parent, name, module_name):
    
    if find_spec(module_name) is None:
        messagebox.showinfo(
            "GUI unavailable",
            f"{name} is not connected yet.\nExpected module: {module_name}",
            parent=parent,
        )
        return

    try:
        subprocess.Popen(
            [sys.executable, "-m", module_name],
            cwd=PROJECT_ROOT,
        )
    except OSError as error:
        messagebox.showerror("Could not open GUI", str(error), parent=parent)


def main():
    
    ctk.set_appearance_mode("dark")

    root = ctk.CTk(fg_color="#0B1220")
    root.title("Graph Colouring Studio")
    root.geometry("600x420")
    root.minsize(480, 360)

    panel = ctk.CTkFrame(root, fg_color="#151F31", corner_radius=16)
    panel.pack(fill=tk.BOTH, expand=True, padx=24, pady=24)

    ctk.CTkLabel(
        panel,
        text="Graph Colouring Studio",
        font=("Segoe UI", 26, "bold"),
    ).pack(pady=(24, 4))

    ctk.CTkLabel(
        panel,
        text="Choose an algorithm to open its workspace.",
        text_color="#94A3B8",
    ).pack(pady=(0, 18))

    for name, module_name in ALGORITHMS:
        ctk.CTkButton(
            panel,
            text=name,
            height=44,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=lambda name=name, module_name=module_name: open_algorithm(
                root, name, module_name
            ),
        ).pack(fill=tk.X, padx=32, pady=6)

>>>>>>> 785d2b887f1b4ba00dec216687bc20857ddafe11
    root.mainloop()


if __name__ == "__main__":
<<<<<<< HEAD
    main()
=======
    main()
>>>>>>> 785d2b887f1b4ba00dec216687bc20857ddafe11
