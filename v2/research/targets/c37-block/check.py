"""Check the triangle case in local.md. Standard library, Python 3."""
from collections import Counter
from itertools import combinations, product

V = tuple(range(11))
TRIPLES = tuple(combinations(V, 3))
SUB = {s: tuple(combinations(s, 2)) for s in TRIPLES}


def candidates():
    # Distinguish a triangle 0,1,2 in G and label the remaining bipartite graph.
    # In each part, sort interchangeable vertices by their neighbor mask.
    for left, missing in ((4, False), (4, True), (3, False)):
        a, b = V[3:3+left], V[3+left:]
        edges = set(product(a, b))
        if missing:
            edges.remove((a[0], b[0]))
        required = 28 - 3 - len(edges)
        deg = Counter(i for p in edges for i in p)
        masks = [tuple(i for i in range(3) if m >> i & 1) for m in range(8)]

        def expand(v, chosen, used, triangles):
            if triangles > 3 or used > required:
                return
            if v == 11:
                if used == required:
                    links = {(i, j) for j, m in chosen.items() for i in masks[m]}
                    yield set(SUB[(0, 1, 2)]) | edges | links
                return
            for m, neighbors in enumerate(masks):
                if not 4 <= deg[v] + len(neighbors) <= 6:
                    continue
                if v not in (a[0], b[0]) and deg[v-1] == deg[v] and m < chosen[v-1]:
                    continue
                # Two distinguished vertices, or one and an earlier vertex.
                add = len(neighbors)*(len(neighbors)-1)//2
                for j, k in chosen.items():
                    if (j, v) in edges:
                        add += len(masks[m & k])
                yield from expand(v+1, {**chosen, v: m}, used+len(neighbors), triangles+add)

        yield from expand(3, {}, 0, 1)


def main():
    counts = Counter()
    for graph in candidates():
        counts['tested'] += 1
        if len(graph) != 28:
            raise ValueError('edge count')
        degrees = Counter(i for p in graph for i in p)
        cost = sum((degrees[i]-6)**2 for i in V)
        # Histogram of the number of positive t-edges in each triple.
        hist = Counter(sum(p not in graph for p in SUB[s]) for s in TRIPLES)
        if cost + 18 + 2*hist[0] > 35:
            continue
        counts['survivors'] += 1
        if (cost, hist[0], hist[1]) != (12, 2, 110):
            raise ValueError((sorted(graph), cost, hist))
    if counts != {'tested': 126, 'survivors': 12}:
        raise ValueError(counts)
    print('126 sorted assignments, 12 within budget. Each has cost 12 and 2, 110 triples with 0, 1 positive edges.')


if __name__ == '__main__':
    main()
