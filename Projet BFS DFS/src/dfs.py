import time
from collections import defaultdict

def read_graph(file_path):
    graph = defaultdict(list)
    with open(file_path, 'r') as f:
        for line in f:
            if line.startswith("#"):
                continue
            u, v = map(int, line.strip().split())
            graph[u].append(v)
    return graph

def dfs(graph, start_node):
    visited = set()
    stack = [start_node]
    order = []

    while stack:
        node = stack.pop()
        if node not in visited:
            visited.add(node)
            order.append(node)
            stack.extend(reversed(graph.get(node, [])))
    return order

def run_dfs(file_path):
    graph = read_graph(file_path)
    start = time.time()
    start_node = next(iter(graph))
    visited_nodes = dfs(graph, start_node)
    end = time.time()
    exec_time = end - start
    print(f"DFS on {file_path}: {len(visited_nodes)} nodes visited in {exec_time:.4f} seconds")
    return exec_time, len(visited_nodes)
