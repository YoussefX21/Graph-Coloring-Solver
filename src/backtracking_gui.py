import customtkinter as ctk
import networkx as nx
import time

from tkinter import messagebox
from colorsys import hsv_to_rgb
from matplotlib.figure import Figure
from matplotlib.patches import Patch
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

if __package__:
    from .algorithms.backtracking import (
        BacktrackingColoring, DSATUR, FixedKColoring, GreedyClique,
    )
else:
    from algorithms.backtracking import (
        BacktrackingColoring, DSATUR, FixedKColoring, GreedyClique,
    )


# ==========================================
# 1. DESIGN SETTINGS
# ==========================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG = "#0B1220"
CARD = "#151F31"
INPUT = "#0F172A"
BLUE = "#2563EB"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"
GREEN = "#34D399"
RED = "#F87171"
ORANGE = "#FBBF24"
BORDER = "#334155"

palette = [
    "#F87171",
    "#60A5FA",
    "#34D399",
    "#FBBF24",
    "#A78BFA",
    "#F472B6",
    "#22D3EE",
    "#FB923C",
    "#A3E635",
    "#818CF8"
]


# ==========================================
# 2. EXAMPLE GRAPHS
# ==========================================

examples = {

    "Improvement Graph (7 Vertices)": (
        7,
        """0 1
0 3
0 6
1 2
1 3
2 4
2 5
4 5
4 6
5 6"""
    ),

    "Cycle Graph (C5)": (
        5,
        """0 1
1 2
2 3
3 4
4 0"""
    ),

    "Triangle Graph (K3)": (
        3,
        """0 1
1 2
2 0"""
    ),

    "Complete Graph (K4)": (
        4,
        """0 1
0 2
0 3
1 2
1 3
2 3"""
    ),

    "Bipartite Graph (K3,3)": (
        6,
        """0 3
0 4
0 5
1 3
1 4
1 5
2 3
2 4
2 5"""
    )
}

defaultExample = "Improvement Graph (7 Vertices)"


# ==========================================
# 3. MAIN WINDOW
# ==========================================

window = ctk.CTk()

window.title("Graph Colouring Studio")
window.geometry("1250x800")
window.minsize(1050, 680)
window.configure(fg_color=BG)

window.grid_columnconfigure(0, weight=1)
window.grid_rowconfigure(1, weight=1)


# ==========================================
# 4. GET GRAPH FROM USER
# ==========================================

def GetGraph():

    n = int(verticesEntry.get())

    if n <= 0:
        raise ValueError(
            "Number of vertices must be positive."
        )

    graph = {v: [] for v in range(n)}

    lines = edgesEntry.get(
        "1.0", "end"
    ).strip().splitlines()

    for line in lines:

        if not line.strip():
            continue

        values = line.split()

        if len(values) != 2:
            raise ValueError(
                "Enter one edge per line: u v"
            )

        u, v = map(int, values)

        if u not in graph or v not in graph:
            raise ValueError(
                "Vertex is outside the valid range."
            )

        if u == v:
            raise ValueError(
                "Self-loops are not allowed."
            )

        if v not in graph[u]:
            graph[u].append(v)
            graph[v].append(u)

    return graph


# ==========================================
# 5. GRAPH COLOR PALETTE
# ==========================================

def GetColor(c):

    if c <= len(palette):
        return palette[c - 1]

    hue = ((c - 1) * 0.61803398875) % 1

    return hsv_to_rgb(hue, 0.7, 0.9)


# ==========================================
# 6. DRAW BEFORE AND AFTER GRAPH
# ==========================================

def DrawGraphs(graph, coloring=None):

    G = nx.Graph()

    G.add_nodes_from(graph)

    for v in graph:
        for u in graph[v]:
            G.add_edge(v, u)

    # Same positions for both graphs
    pos = nx.spring_layout(G, seed=42)

    beforeAx.clear()
    afterAx.clear()

    beforeAx.set_facecolor(INPUT)
    afterAx.set_facecolor(INPUT)

    nodeSize = max(100, min(850, 6000 / len(graph)))

    # Before Coloring

    nx.draw_networkx(
        G,
        pos,
        ax=beforeAx,
        node_color="#64748B",
        node_size=nodeSize,
        edge_color="#64748B",
        font_color="white",
        font_size=10,
        font_weight="bold",
        edgecolors="#CBD5E1",
        linewidths=1.2,
        width=1.5
    )

    beforeAx.set_title(
        "Before Colouring",
        color=TEXT,
        fontsize=12,
        pad=15,
        fontweight="bold"
    )

    # After Coloring

    nodeColors = []

    for v in G.nodes():

        if coloring is None or coloring[v] == 0:
            nodeColors.append("#64748B")

        else:
            nodeColors.append(
                GetColor(coloring[v])
            )

    nx.draw_networkx(
        G,
        pos,
        ax=afterAx,
        node_color=nodeColors,
        node_size=nodeSize,
        edge_color="#64748B",
        font_color="white",
        font_size=10,
        font_weight="bold",
        edgecolors="#CBD5E1",
        linewidths=1.2,
        width=1.5
    )

    afterAx.set_title(
        "After Colouring",
        color=TEXT,
        fontsize=12,
        pad=15,
        fontweight="bold"
    )

    # Color Legend

    if coloring is not None:

        usedColors = sorted(set(coloring.values()))

        legendItems = []

        for c in usedColors:

            if c == 0:
                continue

            legendItems.append(
                Patch(
                    facecolor=GetColor(c),
                    label=f"Color {c}"
                )
            )

        if legendItems:

            afterAx.legend(
                handles=legendItems,
                loc="upper center",
                bbox_to_anchor=(0.5, -0.02),
                ncol=min(3, len(legendItems)),
                fontsize=8,
                facecolor=CARD,
                edgecolor=BORDER,
                labelcolor=TEXT
            )

    beforeAx.set_axis_off()
    afterAx.set_axis_off()

    canvas.draw()

    verticesValue.configure(
        text=str(G.number_of_nodes())
    )

    edgesValue.configure(
        text=str(G.number_of_edges())
    )


# ==========================================
# 7. LOAD EXAMPLE GRAPH
# ==========================================

def LoadExample(choice):

    if choice == "Custom Graph":
        return

    n, edges = examples[choice]

    verticesEntry.delete(0, "end")
    verticesEntry.insert(0, str(n))

    edgesEntry.delete("1.0", "end")
    edgesEntry.insert("1.0", edges)

    PreviewGraph()


def MarkCustom(event=None):

    exampleMenu.set("Custom Graph")


# ==========================================
# 8. CHANGE COLORING MODE
# ==========================================

def ChangeMode(choice):

    if choice == "Minimum K":
        kEntry.configure(state="disabled")

    else:
        kEntry.configure(state="normal")

    PreviewGraph()


# ==========================================
# 9. UPDATE RESULTS
# ==========================================

def SetStatus(message, color):

    statusLabel.configure(
        text=message,
        text_color=color
    )


def ClearResults():

    colorsValue.configure(text="--")
    upperValue.configure(text="--")
    lowerValue.configure(text="--")
    minimumValue.configure(text="--")
    runtimeValue.configure(text="--")
    optimalValue.configure(text="--")
    requestedValue.configure(text="--")

    SetStatus("Ready to run algorithm", MUTED)


# ==========================================
# 10. PREVIEW GRAPH
# ==========================================

def PreviewGraph():

    try:

        graph = GetGraph()

        ClearResults()

        DrawGraphs(graph)

    except ValueError as error:

        messagebox.showerror(
            "Invalid Graph",
            str(error)
        )


# ==========================================
# 11. RUN BACKTRACKING
# ==========================================

def RunAlgorithm():

    try:

        graph = GetGraph()

        timeLimit = float(timeEntry.get())

        if not 0 < timeLimit <= 3600:
            raise ValueError(
                "Enter a time limit between 0 and 3600."
            )

        mode = modeMenu.get()

        if mode == "Fixed K":

            K = int(kEntry.get())

            if K <= 0:
                raise ValueError(
                    "K must be a positive integer."
                )

        ClearResults()

        DrawGraphs(graph)

        SetStatus(
            "Running Backtracking...",
            "#60A5FA"
        )

        runButton.configure(state="disabled")

        window.update_idletasks()

        # Calculate initial bounds for display

        initial = DSATUR(graph)
        upper = len(set(initial.values()))
        lower = GreedyClique(graph)

        upperValue.configure(text=str(upper))
        lowerValue.configure(text=str(lower))

        # ==================================
        # Minimum K Mode
        # ==================================

        if mode == "Minimum K":

            startTime = time.monotonic()

            best, bestK, provedOptimal = (
                BacktrackingColoring(graph, timeLimit)
            )

            elapsed = time.monotonic() - startTime

            DrawGraphs(graph, best)

            colorsValue.configure(text=str(bestK))

            optimalValue.configure(
                text=str(provedOptimal)
            )

            if provedOptimal:

                minimumValue.configure(
                    text=str(bestK)
                )

                SetStatus(
                    "Optimal Solution Found",
                    GREEN
                )

            else:

                minimumValue.configure(
                    text="Unproven"
                )

                SetStatus(
                    "Best Solution Found - Optimality Unproven",
                    ORANGE
                )

        # ==================================
        # Fixed K Mode
        # ==================================

        else:

            requestedValue.configure(text=str(K))

            startTime = time.monotonic()

            color, possible, timedOut = (
                FixedKColoring(graph, K, timeLimit)
            )

            elapsed = time.monotonic() - startTime

            optimalValue.configure(text="N/A")
            minimumValue.configure(text="N/A")

            if possible:

                usedColors = len(set(color.values()))

                DrawGraphs(graph, color)

                colorsValue.configure(
                    text=str(usedColors)
                )

                SetStatus(
                    "Valid Colouring Found",
                    GREEN
                )

            elif timedOut:

                SetStatus(
                    "Time Limit Reached - Result Uncertain",
                    ORANGE
                )

            else:

                SetStatus(
                    "No Valid Colouring Possible",
                    RED
                )

        runtimeValue.configure(
            text=f"{elapsed:.6f} s"
        )

    except ValueError as error:

        ClearResults()

        SetStatus("Invalid Input", RED)

        messagebox.showerror(
            "Invalid Input",
            str(error)
        )

    except RecursionError:

        ClearResults()

        SetStatus("Recursion Limit Reached", RED)

        messagebox.showerror(
            "Search Error",
            "Graph exceeds Python's recursion limit."
        )

    finally:

        runButton.configure(state="normal")


# ==========================================
# 12. RESET APPLICATION
# ==========================================

def Reset():

    exampleMenu.set(defaultExample)

    modeMenu.set("Minimum K")

    kEntry.configure(state="normal")
    kEntry.delete(0, "end")
    kEntry.insert(0, "3")
    kEntry.configure(state="disabled")

    timeEntry.delete(0, "end")
    timeEntry.insert(0, "60")

    LoadExample(defaultExample)


# ==========================================
# 13. HEADER
# ==========================================

header = ctk.CTkFrame(
    window,
    fg_color=BG
)

header.grid(
    row=0,
    column=0,
    sticky="ew",
    padx=24,
    pady=(15, 12)
)

ctk.CTkLabel(
    header,
    text="GRAPH COLOURING STUDIO",
    font=("Segoe UI", 28, "bold"),
    text_color=TEXT
).pack(anchor="w")

ctk.CTkLabel(
    header,
    text="Backtracking | Algorithm Visualization and Analysis",
    font=("Segoe UI", 13),
    text_color=MUTED
).pack(anchor="w")


# ==========================================
# 14. MAIN DASHBOARD
# ==========================================

main = ctk.CTkFrame(
    window,
    fg_color="transparent"
)

main.grid(
    row=1,
    column=0,
    sticky="nsew",
    padx=24,
    pady=(0, 12)
)

main.grid_columnconfigure(1, weight=1)
main.grid_rowconfigure(0, weight=1)


# ==========================================
# 15. CONFIGURATION SIDEBAR
# ==========================================

sidebar = ctk.CTkScrollableFrame(
    main,
    width=285,
    fg_color=CARD,
    corner_radius=14
)

sidebar.grid(
    row=0,
    column=0,
    sticky="nsew",
    padx=(0, 14)
)


def AddLabel(text):

    ctk.CTkLabel(
        sidebar,
        text=text,
        font=("Segoe UI", 12, "bold"),
        text_color=TEXT
    ).pack(
        anchor="w",
        padx=14,
        pady=(7, 3)
    )


ctk.CTkLabel(
    sidebar,
    text="Configuration",
    font=("Segoe UI", 21, "bold"),
    text_color=TEXT
).pack(
    anchor="w",
    padx=14,
    pady=(10, 2)
)


# Algorithm

AddLabel("Algorithm")

ctk.CTkLabel(
    sidebar,
    text="Backtracking",
    fg_color=INPUT,
    text_color="#60A5FA",
    corner_radius=8,
    height=30,
    font=("Segoe UI", 13, "bold")
).pack(fill="x", padx=14)


# Example Graphs

AddLabel("Example Graph")

exampleMenu = ctk.CTkOptionMenu(
    sidebar,
    values=list(examples.keys()) + ["Custom Graph"],
    command=LoadExample,
    height=32,
    fg_color=INPUT,
    button_color=BLUE,
    button_hover_color="#1D4ED8",
    font=("Segoe UI", 12)
)

exampleMenu.pack(fill="x", padx=14)


# Number of Vertices

AddLabel("Number of Vertices")

verticesEntry = ctk.CTkEntry(
    sidebar,
    height=30,
    fg_color=INPUT,
    border_color=BORDER
)

verticesEntry.pack(fill="x", padx=14)

verticesEntry.bind("<KeyRelease>", MarkCustom)


# Graph Edges

AddLabel("Graph Edges")

ctk.CTkLabel(
    sidebar,
    text="One edge per line: u v | Start from 0",
    font=("Segoe UI", 10),
    text_color=MUTED
).pack(anchor="w", padx=14)

edgesEntry = ctk.CTkTextbox(
    sidebar,
    height=100,
    fg_color=INPUT,
    border_width=1,
    border_color=BORDER,
    font=("Consolas", 12)
)

edgesEntry.pack(fill="x", padx=14, pady=3)

edgesEntry.bind("<KeyRelease>", MarkCustom)


# Colouring Mode

AddLabel("Colouring Mode")

modeMenu = ctk.CTkSegmentedButton(
    sidebar,
    values=["Minimum K", "Fixed K"],
    selected_color=BLUE,
    command=ChangeMode,
    height=32
)

modeMenu.pack(fill="x", padx=14)

modeMenu.set("Minimum K")


# Fixed K Input

AddLabel("Number of Colours (K)")

kEntry = ctk.CTkEntry(
    sidebar,
    height=30,
    fg_color=INPUT,
    border_color=BORDER
)

kEntry.pack(fill="x", padx=14)

kEntry.insert(0, "3")
kEntry.configure(state="disabled")


# Time Limit

AddLabel("Time Limit (seconds)")

timeEntry = ctk.CTkEntry(
    sidebar,
    height=30,
    fg_color=INPUT,
    border_color=BORDER
)

timeEntry.pack(fill="x", padx=14)

timeEntry.insert(0, "60")


# Run Button

runButton = ctk.CTkButton(
    sidebar,
    text="Run Backtracking",
    command=RunAlgorithm,
    height=40,
    corner_radius=9,
    fg_color=BLUE,
    hover_color="#1D4ED8",
    font=("Segoe UI", 14, "bold")
)

runButton.pack(
    fill="x",
    padx=14,
    pady=(12, 6)
)


# Preview and Reset Buttons

buttonFrame = ctk.CTkFrame(
    sidebar,
    fg_color="transparent"
)

buttonFrame.pack(
    fill="x",
    padx=14,
    pady=(0, 12)
)

buttonFrame.grid_columnconfigure(0, weight=1)
buttonFrame.grid_columnconfigure(1, weight=1)

ctk.CTkButton(
    buttonFrame,
    text="Preview",
    command=PreviewGraph,
    width=100,
    height=32,
    fg_color="#334155",
    hover_color="#475569"
).grid(
    row=0,
    column=0,
    sticky="ew",
    padx=(0, 4)
)

ctk.CTkButton(
    buttonFrame,
    text="Reset",
    command=Reset,
    width=100,
    height=32,
    fg_color="transparent",
    border_width=1,
    border_color=BORDER,
    hover_color="#334155"
).grid(
    row=0,
    column=1,
    sticky="ew",
    padx=(4, 0)
)


# ==========================================
# 16. RIGHT DASHBOARD
# ==========================================

dashboard = ctk.CTkFrame(
    main,
    fg_color="transparent"
)

dashboard.grid(
    row=0,
    column=1,
    sticky="nsew"
)

dashboard.grid_columnconfigure(0, weight=1)
dashboard.grid_rowconfigure(1, weight=1)


# ==========================================
# 17. STATISTICS CARDS
# ==========================================

stats = ctk.CTkFrame(
    dashboard,
    fg_color="transparent"
)

stats.grid(
    row=0,
    column=0,
    sticky="ew",
    pady=(0, 10)
)


def CreateCard(parent, title, column):

    parent.grid_columnconfigure(
        column,
        weight=1
    )

    frame = ctk.CTkFrame(
        parent,
        fg_color=CARD,
        corner_radius=12
    )

    frame.grid(
        row=0,
        column=column,
        sticky="nsew",
        padx=4
    )

    ctk.CTkLabel(
        frame,
        text=title,
        font=("Segoe UI", 11),
        text_color=MUTED
    ).pack(pady=(8, 0))

    value = ctk.CTkLabel(
        frame,
        text="--",
        font=("Segoe UI", 25, "bold"),
        text_color=TEXT
    )

    value.pack(pady=(0, 8))

    return value


verticesValue = CreateCard(stats, "Vertices", 0)
edgesValue = CreateCard(stats, "Edges", 1)
colorsValue = CreateCard(stats, "Colors Used", 2)
upperValue = CreateCard(stats, "Upper Bound", 3)
lowerValue = CreateCard(stats, "Lower Bound", 4)


# ==========================================
# 18. GRAPH VISUALIZATION PANEL
# ==========================================

graphFrame = ctk.CTkFrame(
    dashboard,
    fg_color=CARD,
    corner_radius=14
)

graphFrame.grid(
    row=1,
    column=0,
    sticky="nsew",
    pady=(0, 10)
)

ctk.CTkLabel(
    graphFrame,
    text="Graph Visualization",
    font=("Segoe UI", 20, "bold"),
    text_color=TEXT
).pack(
    anchor="w",
    padx=18,
    pady=(10, 0)
)

ctk.CTkLabel(
    graphFrame,
    text="Compare the original and coloured graph",
    font=("Segoe UI", 11),
    text_color=MUTED
).pack(anchor="w", padx=18)

figure = Figure(
    figsize=(7, 4),
    dpi=100,
    facecolor=CARD
)

beforeAx = figure.add_subplot(121)
afterAx = figure.add_subplot(122)

figure.subplots_adjust(
    left=0.04,
    right=0.96,
    top=0.86,
    bottom=0.20,
    wspace=0.12
)

canvas = FigureCanvasTkAgg(
    figure,
    master=graphFrame
)

canvas.get_tk_widget().pack(
    fill="both",
    expand=True,
    padx=10,
    pady=8
)


# ==========================================
# 19. PERFORMANCE AND RESULTS
# ==========================================

resultsFrame = ctk.CTkFrame(
    dashboard,
    fg_color=CARD,
    corner_radius=14
)

resultsFrame.grid(
    row=2,
    column=0,
    sticky="ew"
)

ctk.CTkLabel(
    resultsFrame,
    text="Performance & Results",
    font=("Segoe UI", 20, "bold"),
    text_color=TEXT
).pack(
    anchor="w",
    padx=18,
    pady=(12, 8)
)

resultCards = ctk.CTkFrame(
    resultsFrame,
    fg_color="transparent"
)

resultCards.pack(
    fill="x",
    padx=12,
    pady=(0, 8)
)


def CreateResultCard(title, column):

    resultCards.grid_columnconfigure(
        column,
        weight=1
    )

    frame = ctk.CTkFrame(
        resultCards,
        fg_color=INPUT,
        corner_radius=9
    )

    frame.grid(
        row=0,
        column=column,
        sticky="nsew",
        padx=4
    )

    ctk.CTkLabel(
        frame,
        text=title,
        text_color=MUTED,
        font=("Segoe UI", 11)
    ).pack(pady=(8, 2))

    value = ctk.CTkLabel(
        frame,
        text="--",
        text_color=TEXT,
        font=("Segoe UI", 18, "bold")
    )

    value.pack(pady=(0, 8))

    return value


minimumValue = CreateResultCard("Minimum K", 0)
requestedValue = CreateResultCard("Requested K", 1)
optimalValue = CreateResultCard("Proved Optimal", 2)
runtimeValue = CreateResultCard("Execution Time", 3)


# Status Box

statusFrame = ctk.CTkFrame(
    resultsFrame,
    fg_color=INPUT,
    corner_radius=8
)

statusFrame.pack(
    fill="x",
    padx=16,
    pady=(0, 12)
)

ctk.CTkLabel(
    statusFrame,
    text="STATUS",
    font=("Segoe UI", 10, "bold"),
    text_color=MUTED
).pack(
    side="left",
    padx=12,
    pady=10
)

statusLabel = ctk.CTkLabel(
    statusFrame,
    text="Ready to run algorithm",
    font=("Segoe UI", 13, "bold"),
    text_color=MUTED
)

statusLabel.pack(
    side="left",
    padx=10,
    pady=10
)


# ==========================================
# 20. FOOTER
# ==========================================

ctk.CTkLabel(
    window,
    text="GRAPH COLOURING  |  COMPARATIVE ALGORITHM STUDY",
    font=("Segoe UI", 10),
    text_color=MUTED
).grid(
    row=2,
    column=0,
    pady=(0, 8)
)


# ==========================================
# 21. START APPLICATION
# ==========================================

Reset()

window.mainloop()