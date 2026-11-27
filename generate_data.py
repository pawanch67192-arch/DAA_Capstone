"""Creates the sample datasets in data/ (fixed random seed -> reproducible).

Dataset JSON format
{
  "name": "...", "capacity": <van capacity kg>, "depot": 0,
  "graph":   {"num_nodes": N, "edges": [[u, v, km], ...]},
  "parcels": [{"id": "P001", "dest": node, "weight": kg,
               "priority": 1-10, "deadline_hr": hours}, ...]
}
"""
import json
import random


def random_graph(num_nodes, rng, extra_edge_factor=2):
    """Connected random graph: random spanning tree + extra edges."""
    edges, seen = [], set()
    for v in range(1, num_nodes):                       # spanning tree => connected
        u = rng.randrange(v)
        edges.append([u, v, rng.randint(1, 20)])
        seen.add((u, v))
    for _ in range(extra_edge_factor * num_nodes):
        u, v = rng.sample(range(num_nodes), 2)
        a, b = min(u, v), max(u, v)
        if (a, b) not in seen:
            seen.add((a, b))
            edges.append([a, b, rng.randint(1, 20)])
    return edges


def make_dataset(name, num_nodes, num_parcels, capacity, seed):
    rng = random.Random(seed)
    return {
        "name": name,
        "capacity": capacity,
        "depot": 0,
        "graph": {"num_nodes": num_nodes, "edges": random_graph(num_nodes, rng)},
        "parcels": [
            {
                "id": f"P{i:04d}",
                "dest": rng.randint(1, num_nodes - 1),
                "weight": rng.randint(1, 20),
                "priority": rng.randint(1, 10),
                "deadline_hr": rng.randint(1, 72),
            }
            for i in range(1, num_parcels + 1)
        ],
    }


if __name__ == "__main__":
    specs = [
        ("small", 10, 8, 30, 1),        # small enough to trace by hand
        ("medium", 100, 150, 100, 2),
        ("large", 1000, 600, 200, 3),
    ]
    for name, nodes, parcels, cap, seed in specs:
        data = make_dataset(name, nodes, parcels, cap, seed)
        with open(f"data/{name}.json", "w") as f:
            json.dump(data, f, indent=1)
        print(f"data/{name}.json  nodes={nodes} parcels={parcels} capacity={cap}")
