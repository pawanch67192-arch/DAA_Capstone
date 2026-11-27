"""Correctness tests. Run:  python tests.py"""
import itertools
import random

from graph import Graph, dijkstra, dijkstra_array, build_path
from knapsack import knapsack_dp
from planner import load_dataset, plan_deliveries
from sorting import merge_sort, insertion_sort, sort_parcels
from tsp import nearest_neighbor_tour, optimal_tour_bruteforce

rng = random.Random(42)


def test_sorting():
    for n in (0, 1, 2, 10, 500):
        data = [rng.randint(0, 50) for _ in range(n)]
        assert merge_sort(data) == sorted(data)
        assert insertion_sort(data) == sorted(data)
    # stability: equal keys keep original order
    pairs = [(1, "a"), (0, "b"), (1, "c"), (0, "d")]
    assert merge_sort(pairs, key=lambda p: p[0]) == [(0, "b"), (0, "d"), (1, "a"), (1, "c")]
    ps = [{"id": "A", "deadline_hr": 5, "priority": 1}, {"id": "B", "deadline_hr": 5, "priority": 9},
          {"id": "C", "deadline_hr": 2, "priority": 1}]
    assert [p["id"] for p in sort_parcels(ps)] == ["C", "B", "A"]
    print("PASS sorting (matches sorted(), stable, deadline->priority order)")


def test_knapsack():
    for _ in range(200):
        n = rng.randint(1, 10)
        w = [rng.randint(1, 10) for _ in range(n)]
        v = [rng.randint(1, 50) for _ in range(n)]
        cap = rng.randint(1, 30)
        best, chosen, _ = knapsack_dp(w, v, cap)
        brute = max(sum(v[i] for i in c)
                    for r in range(n + 1) for c in itertools.combinations(range(n), r)
                    if sum(w[i] for i in c) <= cap)
        assert best == brute
        assert sum(w[i] for i in chosen) <= cap
        assert sum(v[i] for i in chosen) == best
    print("PASS knapsack (200 random cases equal brute-force optimum)")


def random_graph(n):
    g = Graph(n)
    for v in range(1, n):
        g.add_edge(rng.randrange(v), v, rng.randint(1, 20))
    for _ in range(2 * n):
        a, b = rng.sample(range(n), 2)
        g.add_edge(a, b, rng.randint(1, 20))
    return g


def floyd_warshall(g):
    d = [[float("inf")] * g.n for _ in range(g.n)]
    for u in range(g.n):
        d[u][u] = 0
        for v, w in g.adj[u]:
            d[u][v] = min(d[u][v], w)
    for k in range(g.n):
        for i in range(g.n):
            for j in range(g.n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d


def test_dijkstra():
    for _ in range(20):
        g = random_graph(rng.randint(2, 25))
        ref = floyd_warshall(g)
        for s in range(g.n):
            dist, pred = dijkstra(g, s)
            assert dist == ref[s]
            assert dijkstra_array(g, s) == ref[s]
            t = rng.randrange(g.n)
            path = build_path(pred, s, t)
            cost = sum(min(w for x, w in g.adj[a] if x == b) for a, b in zip(path, path[1:]))
            assert cost == dist[t]
    print("PASS dijkstra (heap + array versions match Floyd-Warshall; paths valid)")


def test_tsp():
    ratios = []
    for _ in range(30):
        g = random_graph(12)
        pts = rng.sample(range(1, 12), 7)
        dist = {p: dijkstra(g, p)[0] for p in pts + [0]}
        order, nn = nearest_neighbor_tour(dist, 0, pts)
        _, opt = optimal_tour_bruteforce(dist, 0, pts)
        assert sorted(order) == sorted(pts) and nn >= opt
        ratios.append(nn / opt)
    print(f"PASS tsp (tour valid, never shorter than optimum; "
          f"avg NN/optimal = {sum(ratios)/len(ratios):.3f}, worst = {max(ratios):.3f})")


def test_end_to_end():
    for name in ("small", "medium", "large"):
        data, g = load_dataset(f"data/{name}.json")
        trips, too_heavy, _ = plan_deliveries(data, g)
        ids = [p["id"] for t in trips for p in t["parcels"]]
        assert len(ids) == len(set(ids)) == len(data["parcels"]) - len(too_heavy)
        for t in trips:
            assert t["weight"] <= data["capacity"]
            assert t["path"][0] == t["path"][-1] == data["depot"]
    print("PASS end-to-end (every parcel delivered once, no overload, routes start/end at depot)")


if __name__ == "__main__":
    test_sorting(); test_knapsack(); test_dijkstra(); test_tsp(); test_end_to_end()
    print("\nALL TESTS PASSED")
