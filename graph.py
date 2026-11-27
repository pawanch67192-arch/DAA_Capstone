"""Phase 3 (part 1): Customer graph + Dijkstra's shortest path.

Graph format: undirected, weighted (km), stored as an ADJACENCY LIST
    adj[u] = [(v, weight), ...]
Node 0 is the depot; other nodes are customer delivery points.
"""
import heapq

INF = float("inf")


class Graph:
    def __init__(self, num_nodes):
        self.n = num_nodes
        self.adj = [[] for _ in range(num_nodes)]

    def add_edge(self, u, v, w):
        self.adj[u].append((v, w))
        self.adj[v].append((u, w))

    @classmethod
    def from_edges(cls, num_nodes, edges):
        g = cls(num_nodes)
        for u, v, w in edges:
            g.add_edge(u, v, w)
        return g


def dijkstra(graph, source):
    """Binary-heap Dijkstra. O((V + E) log V).
    Returns (dist, pred); pred lets us rebuild the actual path."""
    dist = [INF] * graph.n
    pred = [None] * graph.n
    dist[source] = 0
    heap = [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:               # stale heap entry
            continue
        for v, w in graph.adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                pred[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, pred


def dijkstra_array(graph, source):
    """Simple O(V^2) Dijkstra (no heap) - benchmark baseline only."""
    dist = [INF] * graph.n
    done = [False] * graph.n
    dist[source] = 0
    for _ in range(graph.n):
        u, best = -1, INF
        for i in range(graph.n):
            if not done[i] and dist[i] < best:
                u, best = i, dist[i]
        if u == -1:
            break
        done[u] = True
        for v, w in graph.adj[u]:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    return dist


def build_path(pred, source, target):
    """Rebuild source -> target node list from a predecessor array."""
    path = [target]
    while path[-1] != source:
        p = pred[path[-1]]
        if p is None:
            return []                 # unreachable
        path.append(p)
    path.reverse()
    return path
