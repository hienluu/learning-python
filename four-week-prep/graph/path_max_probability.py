"""
The problem
- An undirected graph has n nodes, where edge i succeeds with probability succProb[i]. 
  Return the highest probability of getting from start to end, or 0 if there is no path.

Pattern signals
- "Best path" where edge values multiply and you maximize. This is the shortest-path structure with (×, max) in place of (+, min).
- Every factor is at most 1, so extending a path never improves it. That is the analogue of non-negative weights, so Dijkstra is valid.
- Larger limits (n ≤ 10⁴, E ≤ 2·10⁴) mean you should prefer O(E log V).

Plan of attack
- Initialization: Set prob[start] = 1 and all others to 0.
- Relaxing rule: when prob[u] * p > prob[v], in both directions since edges are undirected.
- Heap type: Use a max-heap (Dijkstra) for speed, or rounds (Bellman-Ford) for simplicity.

Brute force
- Run a DFS over all simple paths from start to end, multiplying probabilities and keeping the best. The number of simple paths is exponential.
- From brute force to optimal
- Only the best probability for reaching each node matters, so keep one value per node and relax edges, which is Bellman-Ford. Because probabilities never increase along a path, the node with the highest current probability is final when popped, which is Dijkstra with a max-heap. You can stop as soon as end is popped.

Pitfalls and edge cases
- Initialize to 0, not infinity; the start is 1.
- Python's heap is a min-heap, so push negated probabilities.
- Add both directions for each edge.
- An edge with probability 0 is harmless when multiplying, but breaks log.
- Unreachable naturally returns 0.

Complexity
- Bellman-Ford: O(V·E) time, O(V) space.
- Dijkstra: O(E log V) time, O(V + E) space.

"""
import heapq
import math

def max_path_probability_bellman_ford(n: int, edges: list[list[int]], succProb: list[float], 
                         start_node: int, end_node:int) -> float:
    # bookkeeping
    best: list[float] = [0.0] * n # looking for max, so start with 0
    best[start_node] = 1.0 # multiplying by 1 leaves a number unchanged

    # relaxing n-1 times
    for _ in range(n-1):
        change:bool = False
        for (from_node,to_node), prob in zip(edges, succProb):
            # from from_node to to_node
            if best[from_node] * prob > best[to_node]:
                best[to_node] =  best[from_node] * prob # greater because we want max value
                change = True

            # from to_node to from_node
            if best[to_node] * prob > best[from_node]:  # greater because we want max value
                best[from_node] = best[to_node] * prob
                change = True
        if change == False:
            break

    return best[end_node]


def max_path_probability_dijkstra(n: int, edges: list[list[int]], succProb: list[float], 
                         start_node: int, end_node:int) -> float:

    # edges contain from one edge to another, need to build a graph to include the probability in the edge
    graph: list[list[tuple[int, float]]] = [[] for _ in range(n)] # initializing the number list inside based on # of nodes

    for (from_node,to_node), prob in zip(edges, succProb):
        # because it is undirected, connect both side
        graph[from_node].append((to_node, prob))
        graph[to_node].append((from_node, prob))

    # bookkeeping
    # All the other nodes start at 0.0, meaning "no path found yet."
    best: list[float] = [0.0] * n
    # probabilities are multiplied, so the start needs the value that leaves a product unchanged
    best[start_node] = 1.0

    # Python's heapq is a min-heap, but we want a max-heap
    # initialize min heap with -1.0 (which is 1.0, but negative because we want max heap)
    # so the largest probability becomes the smallest number and pops first
    heap: list[tuple[float,int]] = [(-1.0, start_node)]

    while heap:
        prob, node = heapq.heappop(heap)
        prob = -prob
        if node == end_node:
            return prob

        # explore adjacent nodes
        for v,w in graph[node]:  # v: int (edge), w: float (probability see line initial code of building the graph)
            np_: float = prob * w
            # if new probability is > the best on so far at v, then update and add to heap
            if np_ > best[v]:
                best[v] = np_
                heapq.heappush(heap, (-np_, v))

    return 0.0

def test_max_path_probability(n: int, edges: list[list[int]], succProb: list[float], 
                         start_node: int, end_node:int, expected: float) -> None:

    print(f"\n{'>>' * 6} test_max_path_probability {'<<' * 6}")
    print(f"\n{'^^' * 6} test max_path_probability_dijkstra {'^^' * 6}")
    actual = max_path_probability_dijkstra(n, edges, succProb, start_node, end_node)
    print(f"expected: {expected}, actual: {actual}")
    # tolerance: difference by at most of 1e-9
    assert math.isclose(actual, expected, abs_tol=1e-9), f"got {actual}, expected {expected}"

    print(f"\n{'##' * 6} test max_path_probability_bellman_ford {'##' * 6}")
    actual_bf = max_path_probability_bellman_ford(n, edges, succProb, start_node, end_node)
    print(f"expected: {expected}, actual: {actual_bf}")
    # tolerance: difference by at most of 1e-9
    assert math.isclose(actual_bf, expected, abs_tol=1e-9), f"got {actual_bf}, expected {expected}"

    print("========= end test_max_path_probability ========\n")

if __name__ == "__main__":
    print(f"{'>>' * 6} path max probability {'<<' * 6}")

    # --- Happy paths ---
    test_max_path_probability(3, [[0,1],[1,2],[0,2]], [0.5,0.5,0.2], 0, 2, 0.25)    # LeetCode example 1: two hops (0.25) beat direct (0.2)
    test_max_path_probability(3, [[0,1],[1,2],[0,2]], [0.5,0.5,0.3], 0, 2, 0.3)     # LeetCode example 2: direct (0.3) beats two hops (0.25)
    test_max_path_probability(2, [[0,1]], [0.7], 0, 1, 0.7)                         # single edge
    test_max_path_probability(4, [[0,1],[1,2],[2,3],[0,3]], [0.9,0.9,0.9,0.5], 0, 3, 0.729)          # three reliable hops beat one weak edge
    test_max_path_probability(5, [[0,1],[1,2],[2,3],[3,4],[0,4]], [0.9,0.9,0.9,0.9,0.6], 0, 4, 0.6561)   # four hops still beat direct 0.6

    # --- Returns 0 (no path) ---
    test_max_path_probability(3, [[0,1]], [0.5], 0, 2, 0.0)                         # LeetCode example 3: end node has no edges
    test_max_path_probability(4, [[0,1],[2,3]], [0.9,0.9], 0, 3, 0.0)               # two separate components
    test_max_path_probability(2, [], [], 0, 1, 0.0)                                 # no edges at all
    test_max_path_probability(3, [[0,1],[1,2]], [0.5,0.0], 0, 2, 0.0)               # only route goes through a probability-0 edge

    # --- Edge cases ---
    test_max_path_probability(3, [[1,0],[2,1]], [0.5,0.5], 0, 2, 0.25)              # edges listed "backwards": graph is undirected
    test_max_path_probability(3, [[0,1],[1,2]], [0.5,0.5], 1, 1, 1.0)               # start == end
    test_max_path_probability(3, [[0,1],[1,2]], [1.0,1.0], 0, 2, 1.0)               # certain edges: probability stays 1
    test_max_path_probability(3, [[0,1],[1,2],[0,2]], [0.5,0.0,0.1], 0, 2, 0.1)     # a probability-0 edge on one route, another route works
    test_max_path_probability(4, [[0,1],[1,2],[2,0],[2,3]], [0.9,0.9,0.5,0.8], 0, 3, 0.648)   # cycle 0-1-2: go around (0.81) rather than across (0.5)
    test_max_path_probability(3, [[0,1],[0,1],[1,2]], [0.2,0.8,0.5], 0, 2, 0.4)     # duplicate edge: the stronger one wins