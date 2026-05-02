import os
import time
import statistics
import matplotlib.pyplot as plt
from dfs import run_dfs
from bfs import run_bfs

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "../data")

graph_files = ["Wiki-Vote.txt", "p2p-Gnutella08.txt", "Amazon0302.txt"]
graph_paths = [os.path.join(DATA_DIR, f) for f in graph_files]

N_RUNS = 50

dfs_means = []
dfs_stds = []
bfs_means = []
bfs_stds = []
visited_counts = []


for file_path in graph_paths:
    print(f"\n=== Traitement du fichier : {file_path} ===")
    
    dfs_times = []
    bfs_times = []
    
    dfs_visited_nodes = 0
    bfs_visited_nodes = 0
    
    for _ in range(N_RUNS):
        dfs_time, dfs_visited = run_dfs(file_path)
        bfs_time, bfs_visited = run_bfs(file_path)
        
        dfs_times.append(dfs_time)
        bfs_times.append(bfs_time)
        
        dfs_visited_nodes = dfs_visited
        bfs_visited_nodes = bfs_visited
    
    dfs_mean = sum(dfs_times)/N_RUNS
    bfs_mean = sum(bfs_times)/N_RUNS
    
    dfs_std = statistics.stdev(dfs_times)
    bfs_std = statistics.stdev(bfs_times)
    
    dfs_means.append(dfs_mean)
    dfs_stds.append(dfs_std)
    bfs_means.append(bfs_mean)
    bfs_stds.append(bfs_std)
    visited_counts.append((dfs_visited_nodes, bfs_visited_nodes))
    
    print(f"DFS: {dfs_visited_nodes} nodes visited, {dfs_mean:.4f} s ± {dfs_std:.4f}")
    print(f"BFS: {bfs_visited_nodes} nodes visited, {bfs_mean:.4f} s ± {bfs_std:.4f}")

x_labels = ["Wiki-Vote", "Gnutella08", "Amazon0302"]
x = range(len(x_labels))

plt.figure(figsize=(10,5))
plt.bar([i - 0.15 for i in x], dfs_means, width=0.3, yerr=dfs_stds, capsize=5, label="DFS")
plt.bar([i + 0.15 for i in x], bfs_means, width=0.3, yerr=bfs_stds, capsize=5, label="BFS")
plt.xticks(x, x_labels)
plt.ylabel("Execution time (seconds)")
plt.title(f"DFS vs BFS Execution Time (N={N_RUNS} runs)")
plt.legend()
plt.tight_layout()
plt.show()

print("\nNombre de nœuds visités (DFS, BFS) par graphe :")
for name, counts in zip(x_labels, visited_counts):
    print(f"{name}: DFS={counts[0]}, BFS={counts[1]}")
