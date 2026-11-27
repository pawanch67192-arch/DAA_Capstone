"""Phase 4: runtime tests + charts. Run:  python benchmark.py
Saves PNG charts and a CSV into results/."""
import csv
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from generate_data import make_dataset, random_graph
from graph import Graph, dijkstra, dijkstra_array
from knapsack import knapsack_dp
from planner import plan_deliveries
from sorting import merge_sort, insertion_sort
from tsp import nearest_neighbor_tour, optimal_tour_bruteforce


def timeit(fn, repeat=3):
    """Best-of-N wall-clock time in seconds."""
    best = float("inf")
    for _ in range(repeat):
        t = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t)
    return best


def bench_sorting(rows):
    sizes = [100, 500, 1000, 2000, 4000, 8000]
    ms, ins, py = [], [], []
    for n in sizes:
        rng = random.Random(n)
        data = [rng.random() for _ in range(n)]
        ms.append(timeit(lambda: merge_sort(data)))
        ins.append(timeit(lambda: insertion_sort(data), 1))
        py.append(timeit(lambda: sorted(data)))
        rows += [("sorting", "merge_sort", n, ms[-1]), ("sorting", "insertion_sort", n, ins[-1]),
                 ("sorting", "python_sorted", n, py[-1])]
    plt.figure(figsize=(6, 4))
    plt.plot(sizes, ins, "o-", label="Insertion sort O(n²)")
    plt.plot(sizes, ms, "s-", label="Merge sort O(n log n)")
    plt.plot(sizes, py, "^-", label="Python sorted() (reference)")
    plt.xlabel("number of parcels (n)"); plt.ylabel("time (s)")
    plt.title("Parcel sorting runtime"); plt.legend(); plt.grid(alpha=.3)
    plt.tight_layout(); plt.savefig("results/chart_sorting.png", dpi=130); plt.close()


def bench_knapsack(rows):
    sizes = [25, 50, 100, 200, 400]
    cap = 200
    times = []
    for n in sizes:
        rng = random.Random(n)
        w = [rng.randint(1, 20) for _ in range(n)]
        v = [rng.randint(10, 100) for _ in range(n)]
        times.append(timeit(lambda: knapsack_dp(w, v, cap)))
        rows.append(("knapsack", f"capacity={cap}", n, times[-1]))
    plt.figure(figsize=(6, 4))
    plt.plot(sizes, times, "o-", color="tab:green")
    plt.xlabel("number of parcels (n), capacity = 200 kg"); plt.ylabel("time (s)")
    plt.title("Knapsack DP runtime - grows linearly in n·W"); plt.grid(alpha=.3)
    plt.tight_layout(); plt.savefig("results/chart_knapsack.png", dpi=130); plt.close()


def bench_dijkstra(rows):
    sizes = [100, 200, 400, 800, 1200]
    heap, arr = [], []
    for n in sizes:
        rng = random.Random(n)
        g = Graph.from_edges(n, random_graph(n, rng))
        heap.append(timeit(lambda: dijkstra(g, 0)))
        arr.append(timeit(lambda: dijkstra_array(g, 0), 2))
        rows += [("dijkstra", "heap", n, heap[-1]), ("dijkstra", "array", n, arr[-1])]
    plt.figure(figsize=(6, 4))
    plt.plot(sizes, arr, "o-", label="Array version O(V²)")
    plt.plot(sizes, heap, "s-", label="Heap version O((V+E) log V)")
    plt.xlabel("number of delivery points (V)"); plt.ylabel("time (s) per source")
    plt.title("Dijkstra runtime"); plt.legend(); plt.grid(alpha=.3)
    plt.tight_layout(); plt.savefig("results/chart_dijkstra.png", dpi=130); plt.close()


def bench_tsp(rows):
    sizes = [10, 25, 50, 100, 200, 400]
    times = []
    for k in sizes:
        rng = random.Random(k)
        pts = list(range(1, k + 1))
        dist = {a: {b: rng.randint(1, 100) for b in range(k + 1)} for a in range(k + 1)}
        times.append(timeit(lambda: nearest_neighbor_tour(dist, 0, pts)))
        rows.append(("tsp_nn", "nearest_neighbor", k, times[-1]))
    plt.figure(figsize=(6, 4))
    plt.plot(sizes, times, "o-", color="tab:red")
    plt.xlabel("stops in one trip (k)"); plt.ylabel("time (s)")
    plt.title("Nearest-neighbour TSP runtime - O(k²)"); plt.grid(alpha=.3)
    plt.tight_layout(); plt.savefig("results/chart_tsp.png", dpi=130); plt.close()


def bench_tsp_quality():
    """How far from optimal is Nearest Neighbour? (8 stops, 40 random graphs)"""
    rng = random.Random(7)
    ratios = []
    for _ in range(40):
        n = 14
        g = Graph.from_edges(n, random_graph(n, rng))
        pts = rng.sample(range(1, n), 8)
        dist = {p: dijkstra(g, p)[0] for p in pts + [0]}
        ratios.append(nearest_neighbor_tour(dist, 0, pts)[1] / optimal_tour_bruteforce(dist, 0, pts)[1])
    return sum(ratios) / len(ratios), max(ratios)


def bench_pipeline(rows):
    names = ["small", "medium", "large"]
    steps = ["sort", "knapsack", "dijkstra", "tsp+route"]
    specs = {"small": (10, 8, 30, 1), "medium": (100, 150, 100, 2), "large": (1000, 600, 200, 3)}
    per_step = {s: [] for s in steps}
    labels = []
    for name in names:
        nodes, parcels, cap, seed = specs[name]
        data = make_dataset(name, nodes, parcels, cap, seed)
        g = Graph.from_edges(nodes, data["graph"]["edges"])
        trips, _, tm = plan_deliveries(data, g)
        labels.append(f"{name}\n({parcels} parcels,\n{nodes} nodes)")
        for s in steps:
            per_step[s].append(tm[s])
            rows.append(("pipeline", f"{name}:{s}", parcels, tm[s]))
    plt.figure(figsize=(7, 4.5))
    bottom = [0] * len(names)
    for s in steps:
        plt.bar(labels, per_step[s], bottom=bottom, label=s)
        bottom = [b + v for b, v in zip(bottom, per_step[s])]
    plt.ylabel("time (s)"); plt.title("Full pipeline runtime by step")
    plt.legend(); plt.grid(axis="y", alpha=.3)
    plt.tight_layout(); plt.savefig("results/chart_pipeline.png", dpi=130); plt.close()
    return names, steps, per_step


if __name__ == "__main__":
    rows = []
    print("benchmarking sorting ...");   bench_sorting(rows)
    print("benchmarking knapsack ...");  bench_knapsack(rows)
    print("benchmarking dijkstra ...");  bench_dijkstra(rows)
    print("benchmarking tsp ...");       bench_tsp(rows)
    avg, worst = bench_tsp_quality()
    print(f"TSP quality: nearest-neighbour is on average {avg:.3f}x optimal (worst {worst:.3f}x)")
    names, steps, per_step = bench_pipeline(rows)
    print("\nPipeline runtime (ms):")
    print(f"{'dataset':<8}" + "".join(f"{s:>12}" for s in steps))
    for i, n in enumerate(names):
        print(f"{n:<8}" + "".join(f"{per_step[s][i]*1000:12.2f}" for s in steps))
    with open("results/runtimes.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["component", "variant", "input_size", "seconds"])
        w.writerows(rows)
    print("\nSaved charts and results/runtimes.csv")
