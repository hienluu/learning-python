"""
The problem: n cities are joined by one-way flights, and each flight has a price. 
Find the cheapest way from src to dst with at most k stops, which means at most k+1 flights. 
Return -1 if there's no such route.

Pattern signals
- The edges are weighted and directed, prices are never negative, and it asks for a shortest path, 
  like this morning's Network Delay Time.
- The twist is the hop limit, which makes "cheapest" and "fewest hops" pull against each other.
- That breaks plain Dijkstra. Once Dijkstra settles a city at its cheapest cost, it throws away a pricier path with fewer hops. 
  That path might be the only one that reaches dst within the limit.
- Shortest paths with a hop limit point to Bellman-Ford. 
- After round i, each city holds the best cost using at most i flights.

Plan of attack
- Ask first: Can a city repeat? (It can, but with nonnegative prices it never helps.) Are there duplicate flights? 
  Does k count stops or flights?
- Brute force: DFS every path from src with up to k+1 flights and keep the minimum. That's exponential in the worst case.
- Notice that the state is the city plus how many flights you've used, not the city alone. That's the key reframe.
- Bellman-Ford fits this exactly: relax every edge once per round, for k+1 rounds. Each round extends paths by one flight.
- The crucial detail: relax from a copy of last round's costs. Otherwise one round can chain two flights and slip past the limit.

Options explored
- Bellman-Ford, k+1 rounds: O(k·E) time, O(n) space, about ten lines. It's the lowest interview risk once you remember the copy.
- Dijkstra on (cost, city, stops): order the heap by cost and track the fewest stops seen per city. 
  Skip a popped entry only if it doesn't beat that stop count. It's faster on sparse graphs in practice, but the pruning rule is easy to get wrong.
- BFS by level: each BFS layer is one more flight. Keep a best-cost array and only enqueue a city when its cost improves. 
  It has the same shape as Bellman-Ford with a bit more code.

Pitfalls and edge cases
- Forgetting the copy lets round i use i+2 flights. Test 0→1 (100), 1→2 (100), 0→2 (500) with k=0: the answer is 500, not 200.
- Off by one: k stops means k+1 flights, so k+1 rounds.
- Skip relaxing from cities still at infinity, so that inf + price never sneaks in.
- Also test src equal to dst (cost 0), an unreachable dst (-1) and k larger than n.
- Standard Dijkstra with a visited set passes many tests and fails the tricky ones.

Complexity
- Time O((k+1)·E): k+1 rounds, and each round scans all E flights once.
- Space O(n): two cost arrays of length n, the current one and the copy. You loop over the flight list directly, so you don't need an adjacency list.

"""

# build on top of bellman_ford main algorithm
def find_cheapest_flight(no_cities: int, flights:list[list[int]], src:int, dest:int, max_stops:int) -> int:
    INF = float("inf")
    # prices[v] = cheapest cost to reach v using at most i flights
    prices:list[int] = [INF] * no_cities
    # initialize price at src to itself is 0
    prices[src] = 0
    parent:list[int] = [-1] * no_cities
    parents:list[list[int]] = []

    # max_stops mean at most max_stops + 1 flights
    for _ in range(max_stops+1):
        # relax from last round's values only

        # prices holds last round's costs and is only read (prices[u] + cost)
        # nxt holds this round's costs and is only written (nxt[v] = ...)
        # Plain Bellman-Ford with no stop limit can skip the copy, because using a fresh value early only makes it reach the
        # answer sooner. You need the copy only when the number of edges is limited, as it is here
        nxt = prices[:] # clone over from price list to nxt. nxt = prices would be just copy a point to the same list

        nxt_parent:list[int] = parent[:] # copy the parent list over
        for u, v, cost in flights:
            if prices[u] == INF:
                continue # u not reachable yet within this limit
            if prices[u] + cost < nxt[v]:
                nxt[v] = prices[u] + cost
                nxt_parent[v] = u
        prices = nxt # prices is now updated with changes in nxt after currentr round
        parent = nxt_parent
        parents.append(parent)

    if prices[dest] == INF:
        return -1

    print_path(src, dest, parents)
    return prices[dest]

def print_path(src:int, dest:int, parents:list[list[int]]) -> None:
    path:list[int] = [dest]
    node, level = dest, len(parents) - 1
    while node != src:
        node = parents[level][node]
        level -= 1
        path.append(node)

    path.reverse()
    print(f">>>>> path: {path}")


def test_find_cheapest_flight(no_cities: int, flights:list[list[int]], src:int, dest:int, max_stops:int, expected:int) -> None:
    print(f"{'***' * 6} test_find_cheapest_flight {'***' * 6}")
    print(f"no_cities: {no_cities}, src: {src}, dest: {dest}, max_stops: {max_stops}")
    print(f"flights: {flights}")
    
    actual = find_cheapest_flight(no_cities, flights, src, dest, max_stops)
    print(f"expected: {expected}, actual: {actual}\n")
    assert actual == expected, f"expected: {expected} actual: {actual}"

if __name__ == "__main__":
    print(f"{'>>' * 6} cheapest flight with k stops {'<<' * 6}")

    
    # --- happy paths ---
    test_find_cheapest_flight(3, [[0,1,100],[1,2,100],[0,2,500]], 0, 2, 1,200)    # one stop beats the direct flight
    test_find_cheapest_flight(4, [[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]], 0, 3, 1, 700)   # LeetCode example 1
    test_find_cheapest_flight(4, [[0,1,100],[1,2,100],[2,3,100],[0,3,500]], 0, 3, 2, 300)   # limit is just enough for the cheap route
    test_find_cheapest_flight(2, [[0,1,50]], 0, 1, 0,  50)      
    
    # --- Returns -1 ---
    test_find_cheapest_flight(3, [[0,1,100],[1,2,100]], 0, 2, 0, -1) 
    test_find_cheapest_flight(4, [[0,1,1],[1,2,1],[2,3,1]], 0, 3, 1, -1)           # route exists but needs 2 stops
    test_find_cheapest_flight(3, [[0,1,100]], 0, 2, 1, -1)                         # destination has no incoming flight
    test_find_cheapest_flight(3, [[1,0,100],[2,1,100]], 0, 2, 2, -1)               # flights are one-way, pointing the wrong direction
    test_find_cheapest_flight(2, [], 0, 1, 0, -1)                                  # no flights at all         

    # --- Edge cases ---
    test_find_cheapest_flight(3, [[0,1,100],[1,2,100]], 1, 1, 0, 0)                # src == dst
    test_find_cheapest_flight(3, [[0,1,1],[1,0,1],[1,2,5]], 0, 2, 1, 6)            # cycle 0 <-> 1 must not confuse it

    # --- Trap for plain Dijkstra ---
    test_find_cheapest_flight(5, [[0,1,1],[1,2,1],[2,3,1],[0,2,5],[3,4,1],[2,4,10]], 0, 4, 2, 7)