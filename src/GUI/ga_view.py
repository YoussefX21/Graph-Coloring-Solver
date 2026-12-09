import tkinter as tk
import networkx as nx
from tkinter import messagebox, ttk

from colorsys import hsv_to_rgb
from src.algorithms.genetic_algorithm import solve_fixed_k , solve_minimum_colors


GRAPH_PRESETS = {
    "Path (4 vertices)": (4, "0 1\n1 2\n2 3"),
    "Triangle (K3)": (3, "0 1\n1 2\n2 0"),
    "Pentagon (C5)": (5, "0 1\n1 2\n2 3\n3 4\n4 0"),
    "Complete graph (K4)": (4, "0 1\n0 2\n0 3\n1 2\n1 3\n2 3"),
    "Bipartite graph (K3,3)": (6, "0 3\n0 4\n0 5\n1 3\n1 4\n1 5\n2 3\n2 4\n2 5"),
}



class GAView(ttk.Frame):
    

    def __init__(self, parent):
        super().__init__(parent, padding=16)

        self.vertex_count = tk.StringVar(value="4")
        self.mode = tk.StringVar(value="Fixed colours")
        self.k = tk.StringVar(value="2")
        self.max_generations = tk.StringVar(value="100")
        self.population_size = tk.StringVar(value="40")
        self.mutation_rate = tk.StringVar(value="0.1")
        self.status = tk.StringVar()

        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        controls = ttk.Frame(self, padding=(0, 0, 16, 0))
        controls.grid(row=0, column=0, sticky="ns")

        ttk.Label(controls, text="Graph settings").pack(anchor="w")

        ttk.Label(controls, text="Example graph").pack(
            anchor="w", pady=(12, 0)
        )
        preset_menu = ttk.Combobox(
            controls,
            values=tuple(GRAPH_PRESETS),
            state="readonly",
        )
        preset_menu.set("Path (4 vertices)")
        preset_menu.pack(fill="x")
        preset_menu.bind("<<ComboboxSelected>>", self.load_preset)

        ttk.Label(controls, text="Vertex count").pack(
            anchor="w", pady=(12, 0)
        )
        ttk.Entry(controls, textvariable=self.vertex_count, width=24).pack(
            fill="x"
        )

        ttk.Label(controls, text="Edges, one pair per line").pack(
            anchor="w", pady=(12, 0)
        )
        self.edges_input = tk.Text(controls, width=24, height=6)
        self.edges_input.pack(fill="x")
        self.edges_input.insert("1.0", "0 1\n1 2\n2 3")

        ttk.Label(controls, text="Colour mode").pack(
            anchor="w", pady=(12, 0)
        )
        mode_input = ttk.Combobox(
            controls,
            textvariable=self.mode,
            values=("Fixed colours", "Minimum colours"),
            state="readonly",
        )
        mode_input.pack(fill="x")
        mode_input.bind("<<ComboboxSelected>>", self.update_mode)

        ttk.Label(controls, text="Maximum colors allowed (k)").pack(
            anchor="w", pady=(12, 0)
        )

       
        self.k_input = ttk.Entry(controls, textvariable=self.k)
        self.k_input.pack(fill="x")

        ttk.Label(controls, text="Generation limit").pack(
            anchor="w", pady=(12, 0)
        )
        ttk.Entry(controls, textvariable=self.max_generations).pack(fill="x")

        ttk.Label(controls, text="Population size").pack(
            anchor="w", pady=(12, 0)
        )
        ttk.Entry(controls, textvariable=self.population_size).pack(fill="x")

        ttk.Label(controls, text="Mutation rate (0 to 1)").pack(
            anchor="w", pady=(12, 0)
        )
        ttk.Entry(controls, textvariable=self.mutation_rate).pack(fill="x")

        ttk.Button(controls, text="Preview graph", command=self.preview_graph).pack(
            fill="x", pady=(16, 0)
        )
        ttk.Button(controls, text="Run GA", command=self.run_ga).pack(
            fill="x", pady=(6, 0)
        )

        graphs = ttk.LabelFrame(self, text="Graph visualization", padding=8)
        graphs.grid(row=0, column=1, sticky="nsew")
        graphs.columnconfigure(0, weight=1, uniform="graph")
        graphs.columnconfigure(1, weight=1, uniform="graph")
        graphs.rowconfigure(1, weight=1)

        ttk.Label(graphs, text="Before Colouring").grid(row=0, column=0)
        ttk.Label(graphs, text="After Colouring").grid(row=0, column=1)

        self.before_canvas = tk.Canvas(
            graphs, width=280, height=280,
            background="#151F31", highlightthickness=0,
        )
        self.after_canvas = tk.Canvas(
            graphs, width=280, height=280,
            background="#151F31", highlightthickness=0,
        )
        self.before_canvas.grid(row=1, column=0, sticky="nsew", padx=(0, 4))
        self.after_canvas.grid(row=1, column=1, sticky="nsew", padx=(4, 0))

        ttk.Label(self, textvariable=self.status).grid(
            row=1, column=1, sticky="w", pady=(10, 0)
        )

        self.after_idle(self.preview_graph)


    def load_preset(self, event):
   
        vertex_count, edge_text = GRAPH_PRESETS[event.widget.get()]

        self.vertex_count.set(str(vertex_count))
        self.edges_input.delete("1.0", "end")
        self.edges_input.insert("1.0", edge_text)

        self.preview_graph()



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

    def run_ga(self):
        
        try:
            vertex_count, edges = self.read_graph()
            population_size = int(self.population_size.get())
            mutation_rate = float(self.mutation_rate.get())
            max_generations = int(self.max_generations.get())
            if max_generations < 0:
                raise ValueError("Generation limit must be zero or higher.")

            if self.mode.get() == "Fixed colours":
                k = int(self.k.get())
                result = solve_fixed_k(
                    vertex_count,
                    edges,
                    k,
                    population_size=population_size,
                    max_generations=max_generations,
                    mutation_rate=mutation_rate,
                    seed=42,
                )
            else:
                result = solve_minimum_colors(
                    vertex_count,
                    edges,
                    population_size=population_size,
                    max_generations=max_generations,
                    mutation_rate=mutation_rate,
                    seed=42,
                )
        except ValueError as error:
            messagebox.showerror("Invalid input", str(error), parent=self)
            return

        outcomes = {
            "solved": "Valid colouring",
            "generation_limit": "No valid colouring found within the generation limit",
            "proven_minimum": "Proven minimum",
            "best_found": "Best found",
        }
        if self.mode.get() == "Fixed colours":
            colour_summary = f"Limit: {k} · Used: {result['colors_used']}"
        else:
            colour_summary = f"Colours used: {result['colors_used']}"

        self.draw_graph(vertex_count, edges, result["coloring"])
        self.status.set(
            f"{outcomes[result['status']]}\n"
            f"{colour_summary} · {result['conflicts']} conflicts · "
            f"{result['generations']} generations · {result['runtime_seconds']:.3f} s"
        )

    def draw_graph(self, vertex_count, edges, colouring):
        
        graph = nx.Graph()
        graph.add_nodes_from(range(vertex_count))
        graph.add_edges_from(edges)
        layout = nx.spring_layout(graph, seed=42)

        palette = {}
        if colouring is not None:
            used_colours = sorted(set(colouring))
            for index, colour in enumerate(used_colours):
                rgb = hsv_to_rgb(index / len(used_colours), 0.55, 0.95)
                palette[colour] = "#" + "".join(
                    f"{round(channel * 255):02x}" for channel in rgb
                )

        for canvas, result in (
            (self.before_canvas, None),
            (self.after_canvas, colouring),
        ):
            canvas.delete("all")
            width = canvas.winfo_width()
            height = canvas.winfo_height()
            scale = max(0, min(width, height) / 2 - 28)
            positions = {
                vertex: (width / 2 + x * scale, height / 2 - y * scale)
                for vertex, (x, y) in layout.items()
            }

            for u, v in edges:
                conflict = result is not None and result[u] == result[v]
                edge_colour = "#F87171" if conflict else "#64748B"
                canvas.create_line(
                    *positions[u], *positions[v], fill=edge_colour, width=2
                )

            for vertex, (x, y) in positions.items():
                fill = "#64748B" if result is None else palette[result[vertex]]
                text_colour = "white" if result is None else "#0F172A"
                canvas.create_oval(
                    x - 16, y - 16, x + 16, y + 16,
                    fill=fill, outline="#CBD5E1", width=2,
                )
                canvas.create_text(x, y, text=str(vertex), fill=text_colour)

def main():
    
    root = tk.Tk()
    root.title("Graph Colouring | Genetic Algorithm")
    root.geometry("780x440")
    GAView(root).pack(fill="both", expand=True)
    root.mainloop()


if __name__ == "__main__":
    main()