from src.algorithms.memetic_algorithm import solve_fixed_k, solve_minimum_colors


def main():
    """Launch the standalone MA dashboard."""
    import json
    import tkinter as tk
    from colorsys import hsv_to_rgb
    from math import cos, sin, tau
    from pathlib import Path
    from tkinter import filedialog, messagebox, ttk

    bg, card, field = "#0B1220", "#151F31", "#0F172A"
    text, muted, blue = "#F8FAFC", "#94A3B8", "#2563EB"
    palette = ("#F87171", "#60A5FA", "#34D399", "#FBBF24", "#A78BFA", "#F472B6")
    examples = {
        "Path (4 vertices)": (4, "0 1\n1 2\n2 3"),
        "Cycle (5 vertices)": (5, "0 1\n1 2\n2 3\n3 4\n4 0"),
        "Triangle (K3)": (3, "0 1\n1 2\n2 0"),
        "Complete graph (K4)": (4, "0 1\n0 2\n0 3\n1 2\n1 3\n2 3"),
    }
    settings = (
        ("population_size", "Population size", 40),
        ("crossover_rate", "Crossover rate", 0.8),
        ("mutation_rate", "Mutation rate", 0.1),
        ("max_generations", "Max generations", 100),
        ("local_steps", "Tabu steps", 10),
    )
    root = tk.Tk()
    root.title("Mematic_GUI")
    root.geometry("1150x760")
    root.minsize(850, 670)
    root.configure(bg=bg)
    root.columnconfigure(1, weight=1)
    root.rowconfigure(1, weight=1)
    root.option_add("*TCombobox*Listbox.background", field)
    root.option_add("*TCombobox*Listbox.foreground", text)
    root.option_add("*TCombobox*Listbox.selectBackground", blue)
    root.option_add("*TCombobox*Listbox.selectForeground", text)
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("MA.TCombobox", fieldbackground=field, background=blue,
                    foreground=text, arrowcolor=text, bordercolor="#334155",
                    lightcolor=field, darkcolor=field, selectbackground=field,
                    selectforeground=text, padding=4)
    style.map("MA.TCombobox", fieldbackground=[("readonly", field)],
              foreground=[("readonly", text)], background=[("active", "#1D4ED8")])

    def label(parent, caption, size=11, *, color=text, bold=False):
        """Create a label using its panel's background."""
        return tk.Label(parent, text=caption, bg=parent["bg"], fg=color,
                        font=("Segoe UI", size, "bold" if bold else "normal"))

    header = tk.Frame(root, bg=bg)
    header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=22, pady=12)
    label(header, "GRAPH COLOURING STUDIO", 25, bold=True).pack(anchor="w")
    label(header, "Memetic Algorithm", 13, color=muted).pack(anchor="w")

    sidebar = tk.Frame(root, bg=card, padx=14, pady=10)
    sidebar.grid(row=1, column=0, sticky="ns", padx=(22, 12), pady=(0, 16))
    sidebar.columnconfigure(1, weight=1)
    label(sidebar, "Configuration", 17, bold=True).grid(
        row=0, column=0, columnspan=2, sticky="w", pady=(0, 8)
    )
    dashboard = tk.Frame(root, bg=bg)
    dashboard.grid(row=1, column=1, sticky="nsew", padx=(0, 22), pady=(0, 16))
    dashboard.columnconfigure(0, weight=1)
    dashboard.rowconfigure(1, weight=1)

    def entry(row, caption, value):
        """Add a labelled entry to the configuration panel."""
        label(sidebar, caption).grid(row=row, column=0, sticky="w", pady=3)
        box = tk.Entry(sidebar, width=9, bg=field, fg=text, insertbackground=text,
                       disabledbackground=field, disabledforeground=muted, relief="flat")
        box.insert(0, str(value))
        box.grid(row=row, column=1, sticky="ew", padx=(8, 0), ipady=3)
        return box

    def selector(row, caption, choices):
        """Add a read-only selector to the configuration panel."""
        label(sidebar, caption).grid(row=row, column=0, sticky="w", pady=4)
        box = ttk.Combobox(sidebar, values=choices, state="readonly",
                           style="MA.TCombobox", width=20)
        box.grid(row=row, column=1, sticky="ew", padx=(8, 0))
        box.current(0)
        return box

    example = selector(1, "Example graph", (*examples, "Custom graph"))
    vertices = entry(2, "Vertices", 4)
    label(sidebar, "Edges (one pair per line)").grid(
        row=3, column=0, columnspan=2, sticky="w", pady=(7, 3)
    )
    edges_box = tk.Text(sidebar, height=5, width=27, bg=field, fg=text,
                        insertbackground=text, font=("Consolas", 11), relief="flat")
    edges_box.grid(row=4, column=0, columnspan=2, sticky="ew")
    mode = selector(5, "Colouring mode", ("Fixed K", "Minimum K"))
    k_entry = entry(6, "Colours (k)", 2)
    entries = {
        name: entry(row, caption, default)
        for row, (name, caption, default) in enumerate(settings, start=7)
    }

    def cards(row, headings):
        """Create one row of metric cards and return their value labels."""
        panel = tk.Frame(dashboard, bg=bg)
        panel.grid(row=row, column=0, sticky="ew", pady=(0, 8))
        values = []
        for col, heading in enumerate(headings):
            panel.columnconfigure(col, weight=1, uniform="metric")
            box = tk.Frame(panel, bg=card, pady=7)
            box.grid(row=0, column=col, sticky="nsew", padx=3)
            label(box, heading, 10, color=muted).pack()
            value = label(box, "—", 18, bold=True)
            value.pack()
            values.append(value)
        return values

    vertex_value, edge_value, colour_value = cards(0, ("Vertices", "Edges", "Colours used"))
    conflict_value, generation_value, runtime_value = cards(
        2, ("Conflicts", "Generations", "Execution time")
    )
    graph_panel = tk.Frame(dashboard, bg=card, padx=12, pady=10)
    graph_panel.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
    graph_panel.rowconfigure(2, weight=1)
    label(graph_panel, "Graph Visualization", 17, bold=True).grid(
        row=0, column=0, columnspan=2, sticky="w", pady=(0, 5)
    )
    canvases = []
    for col, title in enumerate(("Before Colouring", "After Colouring")):
        graph_panel.columnconfigure(col, weight=1, uniform="graph")
        label(graph_panel, title, color=muted).grid(row=1, column=col, pady=4)
        canvas = tk.Canvas(graph_panel, bg=field, highlightthickness=0, width=1, height=1)
        canvas.grid(row=2, column=col, sticky="nsew", padx=4)
        canvases.append(canvas)
    status = label(dashboard, "Ready", color=muted)
    status.grid(row=3, column=0, sticky="w", pady=(1, 0))

    graph = (0, [])
    colouring = None
    history = []
    export_data = None

    def draw(event=None):
        """Draw both graphs with the same vertex positions."""
        n, edges = graph
        for index, canvas in enumerate(canvases):
            canvas.delete("all")
            width, height = canvas.winfo_width(), canvas.winfo_height()
            radius = max(0, min(width, height) / 2 - 23)
            points = [
                (width / 2 + radius * sin(tau * v / n),
                 height / 2 - radius * cos(tau * v / n))
                for v in range(n)
            ]
            for u, v in edges:
                canvas.create_line(*points[u], *points[v], fill="#64748B", width=2)
            for v, (x, y) in enumerate(points):
                fill = "#64748B"
                if index == 1 and colouring is not None:
                    c = colouring[v]
                    if c < len(palette):
                        fill = palette[c]
                    else:
                        rgb = hsv_to_rgb((c * 0.618) % 1, 0.55, 0.95)
                        fill = "#" + "".join(f"{round(part * 255):02x}" for part in rgb)
                r = max(6, min(15, 150 // max(1, n)))
                canvas.create_oval(x-r, y-r, x+r, y+r, fill=fill, outline="#CBD5E1")
                canvas.create_text(x, y, text=str(v), fill=field if fill != "#64748B" else text)

    def read_graph():
        """Validate the vertex count and undirected edge list."""
        n = int(vertices.get())
        if n < 1:
            raise ValueError("Enter at least one vertex.")
        edges = set()
        for line_number, line in enumerate(edges_box.get("1.0", "end").splitlines(), 1):
            if not line.strip():
                continue
            try:
                u, v = map(int, line.split())
            except ValueError:
                raise ValueError(f"Edge line {line_number} needs two vertex numbers.") from None
            if not (0 <= u < n and 0 <= v < n and u != v):
                raise ValueError(f"Edge line {line_number} needs distinct vertices from 0 to {n-1}.")
            edges.add((min(u, v), max(u, v)))
        return n, sorted(edges)

    def preview():
        """Display the graph and clear results from the previous run."""
        nonlocal graph, colouring, export_data
        try:
            graph = read_graph()
        except ValueError as error:
            messagebox.showerror("Invalid graph", str(error), parent=root)
            return
        colouring = None
        history.clear()
        export_data = None
        export_button.configure(state="disabled")
        history_button.configure(state="disabled")
        vertex_value.configure(text=str(graph[0]))
        edge_value.configure(text=str(len(graph[1])))
        for value in (colour_value, conflict_value, generation_value, runtime_value):
            value.configure(text="—")
        status.configure(text="Ready", fg=muted)
        draw()

    def load_example(event=None):
        """Fill the graph inputs from the selected example."""
        if example.get() in examples:
            n, edges = examples[example.get()]
            vertices.delete(0, "end")
            vertices.insert(0, str(n))
            edges_box.delete("1.0", "end")
            edges_box.insert("1.0", edges)
            preview()

    def update_mode(event=None):
        """Enable the colour count when solving with fixed k."""
        k_entry.configure(state="normal" if mode.get() == "Fixed K" else "disabled")

    def reset():
        """Restore the example graph and default MA settings."""
        example.current(0)
        mode.current(0)
        update_mode()
        k_entry.delete(0, "end")
        k_entry.insert(0, "2")
        for name, _, default in settings:
            entries[name].delete(0, "end")
            entries[name].insert(0, str(default))
        load_example()

    def show_history():
        """Display the best and average conflicts for each generation."""
        window = tk.Toplevel(root)
        window.title("Generation history")
        columns = ("Colours (k)", "Generation", "Best conflicts", "Average conflicts")
        table = ttk.Treeview(window, columns=columns, show="headings")
        for column in columns:
            table.heading(column, text=column)
            table.column(column, anchor="center", width=122)
        scrollbar = ttk.Scrollbar(window, command=table.yview)
        table.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        table.pack(fill="both", expand=True)
        for row in history:
            table.insert("", "end", values=(row["k"], row["generation"], row["best"],
                                           f"{row['average']:.2f}"))

    def progress(row):
        """Update the current generation and conflict counts."""
        status.configure(
            text=f"Running k={row['k']}, generation {row['generation']}, "
                 f"best conflicts {row['best']}, average {row['average']:.2f}",
            fg="#60A5FA",
        )
        root.update_idletasks()

    def export_results():
        """Save the graph, settings, and latest run to a JSON file."""
        if export_data is None:
            return
        filename = filedialog.asksaveasfilename(
            parent=root, title="Export MA results", initialfile="ma_run.json",
            defaultextension=".json", filetypes=[("JSON files", "*.json")],
        )
        if not filename:
            return
        try:
            Path(filename).write_text(json.dumps(export_data, indent=2) + "\n", encoding="utf-8")
        except OSError as error:
            messagebox.showerror("Export failed", str(error), parent=root)
            return
        messagebox.showinfo("Results exported", f"Saved to {filename}", parent=root)

    def run():
        """Run the selected MA mode and display its result."""
        nonlocal graph, colouring, export_data
        try:
            n, edges = read_graph()
            options = {"seed": 42, "progress": progress}
            for name, caption, default in settings:
                try:
                    options[name] = type(default)(entries[name].get())
                except ValueError:
                    raise ValueError(f"Enter a valid value for {caption}.") from None
            minimum = mode.get() == "Minimum K"
            k = None if minimum else int(k_entry.get())
            run_button.configure(state="disabled")
            if minimum:
                result = solve_minimum_colors(n, edges, **options)
            else:
                result = solve_fixed_k(n, edges, k, **options)
        except ValueError as error:
            status.configure(text="Invalid input", fg="#F87171")
            messagebox.showerror("Invalid input", str(error), parent=root)
            return
        finally:
            run_button.configure(state="normal")
        graph = (n, edges)
        colouring = result["coloring"]
        history[:] = result["fitness_history"]
        export_data = {
            "algorithm": "Memetic Algorithm",
            "mode": mode.get(),
            "requested_k": k,
            "vertices": n,
            "edges": edges,
            "settings": {name: options[name] for name, _, _ in settings},
            "seed": options["seed"],
            "result": result,
        }
        export_button.configure(state="normal")
        for value, number in (
            (vertex_value, n), (edge_value, len(edges)), (colour_value, result["colors_used"]),
            (conflict_value, result["conflicts"]), (generation_value, result["generations"]),
            (runtime_value, f"{result['runtime_seconds']:.4f} s"),
        ):
            value.configure(text=str(number))
        if result["conflicts"]:
            status.configure(text="Generation limit reached with conflicts", fg="#FBBF24")
        elif minimum:
            outcome = "Minimum confirmed" if result["minimum_proven"] else "Best colouring found"
            status.configure(text=outcome, fg="#34D399")
        else:
            status.configure(text="Valid colouring found", fg="#34D399")
        history_button.configure(state="normal")
        draw()

    run_button = tk.Button(sidebar, text="Run MA", command=run, bg=blue, fg=text,
                           activebackground="#1D4ED8", activeforeground=text, relief="flat")
    run_button.grid(row=12, column=0, columnspan=2, sticky="ew", pady=(10, 5), ipady=5)
    for col, (caption, command) in enumerate((("Preview", preview), ("Reset", reset))):
        tk.Button(sidebar, text=caption, command=command, bg=field, fg=text,
                  relief="flat").grid(row=13, column=col, sticky="ew", padx=2, ipady=3)
    history_button = tk.Button(sidebar, text="View generation history", command=show_history,
                               bg=field, fg=text, disabledforeground=muted, relief="flat")
    history_button.grid(row=14, column=0, columnspan=2, sticky="ew", pady=5, ipady=3)
    export_button = tk.Button(sidebar, text="Export results", command=export_results,
                              bg=field, fg=text, disabledforeground=muted, relief="flat")
    export_button.grid(row=15, column=0, columnspan=2, sticky="ew", pady=(0, 5), ipady=3)
    example.bind("<<ComboboxSelected>>", load_example)
    mode.bind("<<ComboboxSelected>>", update_mode)
    for canvas in canvases:
        canvas.bind("<Configure>", draw)
    reset()
    root.mainloop()


if __name__ == "__main__":
    main()
