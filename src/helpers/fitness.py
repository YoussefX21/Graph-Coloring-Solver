#Youssef 251551
def count_conflicts(coloring , edges) :

    conflicts = 0
    for u , v in edges:
        if coloring[u] == coloring[v]:
            conflicts += 1
    return conflicts