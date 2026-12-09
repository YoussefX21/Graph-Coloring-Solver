from src.helpers.graph_utils import validate_graph


def solve_backtracking(vertices, edges, num_colors):
    """Find a coloring with up to num_colors colors, or return None.

    Vertex IDs must be integers from 0 through n - 1. The returned list
    is indexed by vertex ID and contains colors from 0 through num_colors - 1.
    Raise ValueError for an invalid graph or a nonpositive color count.
    """
    if type(num_colors) is not int or num_colors < 1:
        raise ValueError("num_colors must be a positive integer")

    vertices = list(vertices)
    edges = list(edges)
    if any(type(vertex) is not int for vertex in vertices) or set(vertices) != set(
        range(len(vertices))
    ):
        raise ValueError("Vertex IDs must be integers from 0 through n - 1")
    if not validate_graph(vertices, edges):
        raise ValueError("Invalid graph")

    neighbors = [[] for _ in vertices]
    for u, v in edges:
        if type(u) is not int or type(v) is not int:
            raise ValueError("Edge endpoints must be integer vertex IDs")
        neighbors[u].append(v)
        neighbors[v].append(u)

    uncolored = -1
    coloring = [uncolored] * len(vertices)

    def search(position):
        if position == len(vertices):
            return True

        vertex = vertices[position]
        neighbor_colors = {coloring[neighbor] for neighbor in neighbors[vertex]}
        for color in range(num_colors):
            if color in neighbor_colors:
                continue
            coloring[vertex] = color
            if search(position + 1):
                return True
            coloring[vertex] = uncolored

        return False

    return coloring if search(0) else None
