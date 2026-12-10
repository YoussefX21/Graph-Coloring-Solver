from itertools import combinations
from random import Random 


SIZES = (5,10,15,20)
GRAPH_SEED = 2026 


def make_instances():
    graphs = []

    for n in SIZES : 
        cycle = sorted({
            tuple(sorted((v, (v + 1) % n)))
            for v in range(n)
        })

        complete = list(combinations(range(n) , 2))

        rng = Random(GRAPH_SEED + n)
        planted = {(0,1) , (0,2) , (1,2)}

        for u , v in combinations(range(n) , 2):
            if u % 3 != v % 3 and rng.random() < 0.55:
                planted.add((u,v))


        for family, edges, chi in (
            ("Cycle", cycle, 2 if n % 2 == 0 else 3),
            ("Complete", complete, n),
            ("Planted3", sorted(planted), 3),
        ):
            graphs.append({
                "graph": f"{family}_{n}",
                "family": family,
                "vertices": n,
                "edges": edges,
                "chromatic_number": chi
            })


    return graphs 