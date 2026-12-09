#Youssef 251551
def get_num_vertices(vertices):
    return len(vertices)

def validate_graph(vertices , edges):
    if not vertices :
        return False
    vertex_set = set(vertices)

    if len(vertex_set) != len(vertices):
        return False;

    for edge in edges :
        if len(edge) != 2 :
            return False
        u , v = edge
        if u not in vertex_set or v not in vertex_set:
            return False

        if u == v :
            return False

    return True



def is_valid_coloring(coloring , edges):
    for u , v in edges :
        if not (0 <= u < len(coloring) and 0 <= v < len(coloring)):
            return False
        if coloring[u] == coloring[v] :
            return False

    return True