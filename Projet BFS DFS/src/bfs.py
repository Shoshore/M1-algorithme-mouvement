import time
from collections import defaultdict, deque

def read_graph(file_path):
    graph = defaultdict(list)
    with open(file_path, 'r') as f:
        for line in f:
            if line.startswith("#"):
                continue
            u, v = map(int, line.strip().split())
            graph[u].append(v)
    return graph

def bfs(graph, start_node):
    visited = set()
    queue = deque([start_node])
    order = []

    while queue:
        node = queue.popleft()
        if node not in visited:
            visited.add(node)
            order.append(node)
            queue.extend(graph.get(node, []))
    return order

def run_bfs(file_path):
    graph = read_graph(file_path)
    start = time.time()
    start_node = next(iter(graph))
    visited_nodes = bfs(graph, start_node)
    end = time.time()
    exec_time = end - start
    print(f"BFS on {file_path}: {len(visited_nodes)} nodes visited in {exec_time:.4f} seconds")
    return exec_time, len(visited_nodes)
