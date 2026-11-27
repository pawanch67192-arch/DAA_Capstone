"""Phase 3 (part 2): Nearest-Neighbour TSP approximation.

Visiting every delivery point of a trip and returning to the depot is the
Travelling Salesman Problem (NP-hard). Nearest Neighbour is a greedy
heuristic: from the current stop always go to the closest unvisited stop.
Time O(k^2) for k stops. No constant-factor guarantee in general, but fast
and usually within ~25% of optimal on road-like graphs.
"""
import itertools


def nearest_neighbor_tour(dist, start, stops):
    """dist[a][b] = shortest distance between points a and b.
    Returns (ordered_stops, total_length) for a closed tour start -> ... -> start."""
    unvisited = set(stops)
    order, cur, total = [], start, 0
    while unvisited:
        # ties broken by smaller node id so results are reproducible
        nxt = min(unvisited, key=lambda s: (dist[cur][s], s))
        total += dist[cur][nxt]
        order.append(nxt)
        unvisited.remove(nxt)
        cur = nxt
    total += dist[cur][start]
    return order, total


def optimal_tour_bruteforce(dist, start, stops):
    """Exact answer by trying every permutation (only for <= 9 stops).
    Used in tests/benchmark to measure how good Nearest Neighbour is."""
    best_len, best_order = float("inf"), None
    for perm in itertools.permutations(stops):
        length, cur = 0, start
        for s in perm:
            length += dist[cur][s]
            cur = s
        length += dist[cur][start]
        if length < best_len:
            best_len, best_order = length, list(perm)
    return best_order, best_len
