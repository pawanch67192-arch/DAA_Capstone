# Mini-Courier Planner
**Course:** Design & Analysis of Algorithms (ETCCDA302) – Capstone Assignment
**Student:** _<Pawan Chauhan, 2501730411>_ 

A Python prototype of an intelligent courier planner. Given parcels and a road
network it (1) prioritises parcels, (2) chooses the best parcels for each van trip,
(3) finds shortest paths, and (4) builds a delivery route for every trip.

| Step | Algorithm | File | Complexity |
|---|---|---|---|
| Prioritise parcels | Merge Sort | `sorting.py` | O(n log n) |
| Pack one trip | 0/1 Knapsack (Dynamic Programming) | `knapsack.py` | O(n·W) |
| Shortest paths | Dijkstra (binary heap) | `graph.py` | O((V+E) log V) |
| Order the stops | Nearest-Neighbour TSP approximation | `tsp.py` | O(k²) |

## How to run
Requires Python 3.8+ (only `matplotlib` is needed, and only for the charts).
```
pip install matplotlib
python generate_data.py          # (re)create data/small|medium|large.json
python main.py data/small.json --show-dp   # demo with the DP table printed
python main.py data/medium.json
python main.py data/large.json
python tests.py                  # correctness tests
python benchmark.py              # runtime tests -> results/*.png, results/runtimes.csv
```

## Project structure
```
main.py  planner.py  sorting.py  knapsack.py  graph.py  tsp.py
generate_data.py  tests.py  benchmark.py
data/     small.json  medium.json  large.json
results/  output_*.txt  test_output.txt  benchmark_output.txt  chart_*.png  runtimes.csv
```

---
## Phase 1 – Problem design and planning

**Problem.** A courier depot (node 0) must deliver many parcels to customers. The van
has limited capacity, so deliveries are split into several trips. For each trip we must
choose *which* parcels to load and *in what order* to visit their customers, using
the shortest road distance.

**Parcel attributes** (`data/*.json`)

| field | meaning |
|---|---|
| `id` | parcel id, e.g. P0001 |
| `dest` | graph node of the customer |
| `weight` | kg (integer, 1–20) |
| `priority` | 1 (low) – 10 (high) |
| `deadline_hr` | hours left to deliver (1–72) |

**Data design.** Van `capacity` (kg), `depot` node, and the road network as an undirected weighted
graph: `{"num_nodes": N, "edges": [[u, v, km], ...]}` stored in memory as an **adjacency list**
(`adj[u] = [(v, km), ...]`) – good for sparse road maps.

**Datasets.**

| name | nodes | parcels | capacity | purpose |
|---|---|---|---|---|
| small | 10 | 8 | 30 kg | trace by hand / viva |
| medium | 100 | 150 | 100 kg | normal case |
| large | 1000 | 600 | 200 kg | scalability test |

**How the algorithms work together**
```
parcels.json ─► [Merge Sort by urgency] ─► sorted parcel list
                                               │
          ┌────────────────────────────────────┘
          ▼
   repeat until no parcels left:
   [0/1 Knapsack DP]  → best parcels for this trip (max value, weight ≤ capacity)
          │
          ▼
   [Dijkstra from depot + every stop] → shortest distance between all stops
          │
          ▼
   [Nearest-Neighbour TSP] → visiting order (depot → stops → depot)
          │
          ▼
   expand with Dijkstra predecessors → full road route + length (km)
```

**Why these techniques**
* **Merge Sort** – guaranteed O(n log n) and *stable*, so equal-deadline parcels keep a fixed order.
  Insertion sort is O(n²) (shown in the charts); quick sort has an O(n²) worst case.
* **Knapsack DP** – choosing parcels under a weight limit to maximise value is exactly 0/1 knapsack;
  greedy choices (e.g. "most urgent first") can waste capacity, DP gives the true optimum.
* **Dijkstra** – all road distances are positive, so Dijkstra gives exact shortest paths.
* **Nearest-Neighbour TSP** – the exact tour is NP-hard (k! orders); NN is a fast greedy approximation.

---
## Phase 2 – Package prioritisation and box filling

**Sorting key:** earliest `deadline_hr` first → higher `priority` first → `id`.

**Parcel value used by the knapsack:** `value = priority × 10 + max(0, 48 − deadline_hr)`
(so urgent, high-priority parcels are worth more and are favoured when space is limited).

**DP formulation.** `dp[i][w]` = best value using the first *i* parcels with capacity *w*:
```
dp[i][w] = dp[i-1][w]                                   if weight_i > w
dp[i][w] = max(dp[i-1][w], dp[i-1][w-weight_i] + value_i)   otherwise
```
The chosen parcels are recovered by back-tracking: if `dp[i][w] != dp[i-1][w]`, parcel *i* was taken.

**Evidence:** `results/output_small.txt` prints the sorted list, the full DP table of trip 1
(`--show-dp`) and the selected parcels. Small dataset, trip 1 → P0003, P0001, P0005, P0006, 29/30 kg, value 444.

---
## Phase 3 – Route maker and graph processing
1. The graph is built from the edge list (adjacency list).
2. For a trip with *k* stops, Dijkstra is run from the depot and each stop → shortest distance
   between every pair of points (k+1 runs).
3. Nearest-Neighbour starts at the depot, repeatedly moves to the closest unvisited stop, then returns.
4. The tour is expanded into real road nodes using Dijkstra's predecessor arrays, and its length is summed.

Example (small, trip 1): stops `depot → 8 → 1 → 2 → 3 → depot`, road `0 > 8 > 1 > 8 > 0 > 2 > 0 > 8 > 3 > 8 > 0`, **58 km**.

| dataset | trips | parcels delivered | total distance |
|---|---|---|---|
| small | 4 | 8 / 8 | 159 km |
| medium | 17 | 150 / 150 | 2520 km |
| large | 33 | 600 / 600 | 12552 km |

---
## Phase 4 – Performance testing and optimisation

**Correctness (`python tests.py`)** – all pass:
* Merge sort = Python `sorted()` and is stable.
* Knapsack = brute-force optimum on 200 random cases.
* Dijkstra (both versions) = Floyd–Warshall on 20 random graphs, and the rebuilt paths have the claimed cost.
* TSP tours are valid and never shorter than the brute-force optimum.
* End-to-end: every parcel delivered exactly once, no van overloaded.

**Runtime of the full pipeline (ms, one run on my machine)**

| dataset | sort | knapsack | dijkstra | tsp+route |
|---|---|---|---|---|
| small | 0.02 | 0.05 | 0.05 | 0.02 |
| medium | 0.28 | 4.64 | 8.57 | 0.25 |
| large | 1.29 | 79.29 | 556.70 | 2.29 |

Charts: `results/chart_sorting.png`, `chart_knapsack.png`, `chart_dijkstra.png`, `chart_tsp.png`, `chart_pipeline.png`.

**Observations**
* Sorting is the cheapest step; insertion sort becomes much slower than merge sort as *n* grows.
* Knapsack time grows with n × W (table size).
* Dijkstra dominates on the large dataset because it is run (k+1) times for every trip on a 1000-node graph.
* The heap version of Dijkstra clearly beats the O(V²) array version as V grows.
* Nearest-Neighbour tours were on average about **1.09×** the optimal length (worst ≈ 1.29×) on 8-stop tests.

**Optimisation ideas**
1. *Cache Dijkstra results* across trips (many trips revisit the same nodes) – biggest saving.
2. Run Dijkstra only from stops and stop early once all stops are settled.
3. Use a 1-D rolling DP array when the table is not needed (O(W) memory), or reduce the candidate list per trip.
4. Improve the tour with **2-opt** after Nearest-Neighbour.
5. Make routes deadline-aware (check arrival time vs `deadline_hr`) and add multiple vans.

---
## Phase 5 – Result explanation and demonstration
* Screenshots / output traces: `results/output_small.txt`, `output_medium.txt`, `output_large.txt`
.
* Every number above can be reproduced with the commands in "How to run".
* Result: all parcels are delivered; each trip carries the
  highest-value feasible load, and stops are ordered by nearest-neighbour on true
  shortest-path distances.
* **Limitations:** the trip-by-trip knapsack is greedy over trips (not a global optimum of the number of trips);
  NN has no worst-case guarantee; distances are symmetric.


