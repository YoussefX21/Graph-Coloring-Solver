import tkinter as tk
from math import cos, pi, sin
from tkinter import messagebox, ttk

from colorsys import hsv_to_rgb


class GAView(ttk.Frame):
    algorithm_name = "GA"
    minimum_solver = None
    settings = ()
    show_history = False

    @staticmethod
    def fixed_solver(*args, **kwargs):
        from src.algorithms.genetic_algorithm import solve_fixed_k

        return solve_fixed_k(*args, **kwargs)
    

    def __init__(self, parent):
        
        super().__init__(parent, padding=16)
        self.vertex_count = tk.StringVar(value="4")
        self.mode = tk.StringVar(value="Fixed colours")
        self.k = tk.StringVar(value="2")
        self.status = tk.StringVar()

        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        controls = ttk.Frame(self, padding=(0, 0, 16, 0))
        controls.grid(row=0, column=0, sticky="ns")

        ttk.Label(controls, text="Graph settings").pack(anchor="w")
        ttk.Label(controls, text="Vertex count").pack(anchor="w", pady=(12, 0))
        ttk.Entry(controls, textvariable=self.vertex_count, width=24).pack(fill="x")

        ttk.Label(controls, text="Edges, one pair per line").pack(
            anchor="w", pady=(12, 0)
        )
        self.edges_input = tk.Text(controls, width=24, height=6)
        self.edges_input.pack(fill="x")
        self.edges_input.insert("1.0", "0 1\n1 2\n2 3")

        ttk.Label(controls, text="Colour mode").pack(anchor="w", pady=(12, 0))
        mode_input = ttk.Combobox(
            controls,
            textvariable=self.mode,
            values=("Fixed colours", "Minimum colours"),
            state="readonly",
        )
        mode_input.pack(fill="x")
        mode_input.bind("<<ComboboxSelected>>", self.update_mode)

        ttk.Label(controls, text="Number of colours (k)").pack(
            anchor="w", pady=(12, 0)
        )
        self.k_input = ttk.Entry(controls, textvariable=self.k)
        self.k_input.pack(fill="x")

        self.setting_inputs = {}
        if self.settings:
            settings_frame = ttk.LabelFrame(controls, text="Algorithm settings", padding=8)
            settings_frame.pack(fill="x", pady=(12, 0))
            for row, (name, label, default) in enumerate(self.settings):
                value = tk.StringVar(value=str(default))
                self.setting_inputs[name] = value
                ttk.Label(settings_frame, text=label).grid(row=row, column=0, sticky="w")
                ttk.Entry(settings_frame, textvariable=value, width=8).grid(
                    row=row, column=1, padx=(8, 0), pady=2
                )

        ttk.Button(controls, text="Preview graph", command=self.preview_graph).pack(
            fill="x", pady=(16, 0)
        )
        ttk.Button(controls, text=f"Run {self.algorithm_name}", command=self.run_ga).pack(
            fill="x", pady=(6, 0)
        )

        self.canvas = tk.Canvas(self, background="#111827", highlightthickness=0)
        self.canvas.grid(row=0, column=1, sticky="nsew")
        ttk.Label(self, textvariable=self.status).grid(
            row=1, column=1, sticky="w", pady=(10, 0)
        )
        self.after_idle(self.preview_graph)

        if self.show_history:
            self.fitness_history = []
            self.history_button = ttk.Button(
                controls, text="View generation history",
                command=self.open_generation_history, state="disabled"
            )
            self.history_button.pack(fill="x", pady=(6, 0))

    def show_progress(self, row):
        self.status.set(
            f"Running MA, k={row['k']}, generation {row['generation']}\n"
            f"Best conflicts: {row['best']}, average: {row['average']:.2f}"
        )
        self.update_idletasks()

    def open_generation_history(self):
        window = tk.Toplevel(self)
        window.title("Generation history")
        window.geometry("540x320")
        table = ttk.Treeview(window, columns=("k", "generation", "best", "average"),
                             show="headings")
        for column, heading in (
            ("k", "Colours (k)"), ("generation", "Generation"),
            ("best", "Best conflicts"), ("average", "Average conflicts"),
        ):
            table.heading(column, text=heading)
            table.column(column, width=120, anchor="center")
        scrollbar = ttk.Scrollbar(window, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        table.pack(side="left", fill="both", expand=True)
        for row in self.fitness_history:
            table.insert("", "end", values=(
                row["k"], row["generation"], row["best"], f"{row['average']:.2f}"
            ))

    def update_mode(self, _event):
        
        state = "normal" if self.mode.get() == "Fixed colours" else "disabled"
        self.k_input.configure(state=state)

    def read_graph(self) -> tuple[int, list[tuple[int, int]]]:
        
        vertex_count = int(self.vertex_count.get())
        if vertex_count < 1:
            raise ValueError("Enter at least one vertex.")

        edges = set()
        for line_number, line in enumerate(
            self.edges_input.get("1.0", "end-1c").splitlines(), start=1
        ):
            parts = line.split()
            if not parts:
                continue
            if len(parts) != 2 or not all(part.isdecimal() for part in parts):
                raise ValueError(f"Edge line {line_number} needs two vertex numbers.")

            u, v = map(int, parts)
            if u == v or max(u, v) >= vertex_count:
                raise ValueError(
                    f"Edge line {line_number} needs two different vertices "
                    f"from 0 to {vertex_count - 1}."
                )
            edges.add((min(u, v), max(u, v)))

        return vertex_count, sorted(edges)

    def preview_graph(self):
        
        try:
            vertex_count, edges = self.read_graph()
        except ValueError as error:
            messagebox.showerror("Invalid input", str(error), parent=self)
            return

        self.draw_graph(vertex_count, edges, None)
        self.status.set(
            f"Graph preview · {vertex_count} vertices · {len(edges)} edges"
        )

    def read_solver_settings(self):
        options = {}
        for name, label, default in self.settings:
            try:
                options[name] = type(default)(self.setting_inputs[name].get())
            except ValueError:
                number_type = "a whole number" if isinstance(default, int) else "a number"
                raise ValueError(f"{label} must be {number_type}.") from None
        return options

    def run_ga(self):
        
        minimum_mode = self.mode.get() == "Minimum colours"
        if minimum_mode and self.minimum_solver is None:
            self.status.set("Choose Fixed colours. Minimum mode is pending.")
            return

        try:
            vertex_count, edges = self.read_graph()
            options = self.read_solver_settings()
            if self.show_history:
                options["progress"] = self.show_progress
            if minimum_mode:
                result = self.minimum_solver(vertex_count, edges, seed=42, **options)
            else:
                k = int(self.k.get())
                result = self.fixed_solver(vertex_count, edges, k, seed=42, **options)
        except ValueError as error:
            messagebox.showerror("Invalid input", str(error), parent=self)
            return

        self.draw_graph(vertex_count, edges, result["coloring"])
        if self.show_history:
            self.fitness_history = result["fitness_history"]
            self.history_button.configure(state="normal")
        if minimum_mode:
            outcome = (
                "Minimum confirmed" if result["minimum_proven"] else "Best colouring found"
            )
        elif result["conflicts"] == 0:
            outcome = "Valid colouring"
        else:
            outcome = "No valid colouring found within the generation limit"

        self.status.set(
            f"{outcome}\n"
            f"{result['colors_used']} colours · {result['conflicts']} conflicts · "
            f"{result['generations']} generations\n"
            f"Runtime: {result['runtime_seconds']:.4f} s"
        )

    def draw_graph(self, vertex_count, edges, colouring):
        
        self.canvas.delete("all")
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        radius = max(0, min(width, height) / 2 - 38)
        positions = []

        for vertex in range(vertex_count):
            angle = 2 * pi * vertex / vertex_count - pi / 2
            x = width / 2 + radius * cos(angle)
            y = height / 2 + radius * sin(angle)
            positions.append((x, y))

        for u, v in edges:
            self.canvas.create_line(*positions[u], *positions[v], fill="#64748b", width=2)

        palette = {}
        if colouring is not None:
            used_colours = sorted(set(colouring))
            for index, colour in enumerate(used_colours):
                rgb = hsv_to_rgb(index / len(used_colours), 0.55, 0.95)
                palette[colour] = "#" + "".join(
                    f"{round(channel * 255):02x}" for channel in rgb
                )
        for vertex, (x, y) in enumerate(positions):
            fill = "#cbd5e1" if colouring is None else palette[colouring[vertex]]
            self.canvas.create_oval(
                x - 17, y - 17, x + 17, y + 17, fill=fill, outline=""
            )
            self.canvas.create_text(x, y, text=str(vertex), fill="#111827")


def main():
    
    root = tk.Tk()
    root.title("Graph Colouring | Genetic Algorithm")
    root.geometry("780x440")
    GAView(root).pack(fill="both", expand=True)
    root.mainloop()


if __name__ == "__main__":
    main()
