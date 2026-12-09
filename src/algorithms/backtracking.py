import time

# 1. DSATUR - Upper Bound
def DSATUR(graph):
    color = {v: 0 for v in graph}

    while 0 in color.values():
        uncolored = [v for v in graph if color[v] == 0]

        def saturation(v):
            return len({color[u] for u in graph[v] if color[u] != 0})

        def vertexPriority(v):
            return saturation(v), len(graph[v])

        v = max(uncolored, key=vertexPriority)
        usedColors = {color[u] for u in graph[v]}

        c = 1
        while c in usedColors:
            c += 1

        color[v] = c

    return color

# 2. Greedy Clique - Lower Bound
def GreedyClique(graph):
    bestSize = 0

    for v in graph:
        clique = {v}
        candidates = set(graph[v])

        while candidates:
            def candidatePriority(x):
                return len(candidates & set(graph[x]))

            u = max(candidates, key=candidatePriority)
            clique.add(u)
            candidates = candidates & set(graph[u])

        bestSize = max(bestSize, len(clique))

    return bestSize


# 3. Backtracking Algorithm - Minimum K
def BacktrackingColoring(graph, timeLimit):
    startTime = time.monotonic()

    best = DSATUR(graph)
    bestK = len(set(best.values()))
    lower = GreedyClique(graph)

    color = {v: 0 for v in graph}
    timedOut = False

    def Search(colored, used):
        nonlocal best, bestK, timedOut

        if timedOut:
            return

        if time.monotonic() - startTime >= timeLimit:
            timedOut = True
            return

        if bestK <= lower:
            return

        if used >= bestK:
            return

        if colored == len(graph):
            best = color.copy()
            bestK = used
            return

        uncolored = [v for v in graph if color[v] == 0]

        def saturation(v):
            return len({color[u] for u in graph[v] if color[u] != 0})

        def vertexPriority(v):
            return saturation(v), len(graph[v])

        v = max(uncolored, key=vertexPriority)

        for c in range(1, min(used + 1, bestK - 1) + 1):
            if all(color[u] != c for u in graph[v]):
                color[v] = c
                Search(colored + 1, max(used, c))
                color[v] = 0

                if timedOut or bestK <= lower:
                    return

    if bestK > lower:
        Search(0, 0)

    provedOptimal = (bestK == lower) or (timedOut == False)

    return best, bestK, provedOptimal


# 4. Fixed K Backtracking
def FixedKColoring(graph, K, timeLimit):
    startTime = time.monotonic()

    color = {v: 0 for v in graph}
    timedOut = False

    def Search(colored):
        nonlocal timedOut

        if time.monotonic() - startTime >= timeLimit:
            timedOut = True
            return False

        if colored == len(graph):
            return True

        uncolored = [v for v in graph if color[v] == 0]

        def saturation(v):
            return len({color[u] for u in graph[v] if color[u] != 0})

        def vertexPriority(v):
            return saturation(v), len(graph[v])

        v = max(uncolored, key=vertexPriority)

        for c in range(1, K + 1):
            if all(color[u] != c for u in graph[v]):
                color[v] = c

                if Search(colored + 1):
                    return True

                color[v] = 0

                if timedOut:
                    return False

        return False

    possible = Search(0)

    return color, possible, timedOut


if __name__ == "__main__":
    # 5. Test Graph
    graph = {
        0: [1, 3, 6],
        1: [0, 2, 3],
        2: [1, 4, 5],
        3: [0, 1],
        4: [2, 5, 6],
        5: [2, 4, 6],
        6: [0, 4, 5]
    }

    # 6. Minimum K Test
    initial = DSATUR(graph)

    print("Initial Upper Bound:", len(set(initial.values())))
    print("Lower Bound:", GreedyClique(graph))

    best, bestK, provedOptimal = BacktrackingColoring(graph, 60)

    print("\n--- Minimum K ---")
    print("Best Coloring:", best)
    print("Best Number of Colors:", bestK)
    print("Proved Optimal:", provedOptimal)

    if provedOptimal:
        print("Minimum K:", bestK)

    # 7. Fixed K from User
    print("\n--- Fixed K ---")

    try:
        K = int(input("Enter number of colors: "))

        if K <= 0:
            print("Please enter a positive number.")

        else:
            color, possible, timedOut = FixedKColoring(graph, K, 60)

            if possible:
                print("Valid Coloring:", color)
                print("Coloring is possible with", K, "colors.")

            elif timedOut:
                print("Time limit reached. Result is uncertain.")

            else:
                print("Coloring is not possible with", K, "colors.")

    except ValueError:
        print("Invalid input. Please enter an integer.")
