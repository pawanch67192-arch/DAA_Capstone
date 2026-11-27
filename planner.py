"""Integration: sort -> knapsack -> Dijkstra -> nearest-neighbour TSP.

plan_deliveries() repeats trips until every deliverable parcel is assigned:
  1. Parcels are sorted ONCE by urgency (Merge Sort).
  2. For each trip: 0/1 knapsack DP picks the best parcels that fit the van.
  3. Dijkstra runs from the depot and every stop of the trip -> shortest
     distances between all stops (and the paths to expand the route).
  4. Nearest-neighbour TSP orders the stops; the full road route is rebuilt
     from the Dijkstra predecessor arrays.
"""
import json
import time

from graph import Graph, dijkstra, build_path
from knapsack import select_parcels_for_trip, format_dp_table
from sorting import sort_parcels
from tsp import nearest_neighbor_tour


def load_dataset(path):
    with open(path) as f:
        data = json.load(f)
    g = Graph.from_edges(data["graph"]["num_nodes"], data["graph"]["edges"])
    return data, g


def plan_route(graph, depot, stops, timings=None):
    """Return (stop_order, full_node_path, total_km).
    If a timings dict is given, Dijkstra / TSP time is added to it."""
    points = [depot] + sorted(stops)

    t = time.perf_counter()
    dist_from, pred_from = {}, {}
    for p in points:                                   # k+1 Dijkstra runs
        dist_from[p], pred_from[p] = dijkstra(graph, p)
    t_dij = time.perf_counter() - t

    t = time.perf_counter()
    order, total = nearest_neighbor_tour(dist_from, depot, sorted(stops))
    full_path, cur = [depot], depot
    for nxt in order + [depot]:
        leg = build_path(pred_from[cur], cur, nxt)
        full_path.extend(leg[1:])
        cur = nxt
    t_tsp = time.perf_counter() - t

    if timings is not None:
        timings["dijkstra"] += t_dij
        timings["tsp+route"] += t_tsp
    return order, full_path, total


def plan_deliveries(data, graph, show_dp=False):
    capacity, depot = data["capacity"], data["depot"]
    timings = {"sort": 0.0, "knapsack": 0.0, "dijkstra": 0.0, "tsp+route": 0.0}

    deliverable = [p for p in data["parcels"] if p["weight"] <= capacity]
    too_heavy = [p["id"] for p in data["parcels"] if p["weight"] > capacity]

    t = time.perf_counter()
    remaining = sort_parcels(deliverable)
    timings["sort"] = time.perf_counter() - t

    trips = []
    while remaining:
        t = time.perf_counter()
        chosen, value, weight, dp = select_parcels_for_trip(remaining, capacity)
        timings["knapsack"] += time.perf_counter() - t
        if not chosen:
            break
        if show_dp and not trips:
            print(f"\nDP table for trip 1 ({len(remaining)} candidate parcels, "
                  f"capacity {capacity}):")
            print(format_dp_table(dp, remaining, capacity))

        chosen_ids = {p["id"] for p in chosen}
        remaining = [p for p in remaining if p["id"] not in chosen_ids]
        stops = {p["dest"] for p in chosen if p["dest"] != depot}

        order, path, km = plan_route(graph, depot, stops, timings)
        trips.append({"parcels": chosen, "value": value, "weight": weight,
                      "stop_order": order, "path": path, "km": km})
    return trips, too_heavy, timings
