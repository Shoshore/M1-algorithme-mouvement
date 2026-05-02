from main import plateau, noir, white
import threading
import time
import os

def mesure_temps_ia(func):
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        return result, elapsed
    return wrapper

def log_ia_performance(elapsed, depth, nb_noir, nb_white, tour_num, capture_faite):
    os.makedirs("./out", exist_ok=True)
    filepath = "./out/ia_log_2.csv"
    file_exists = os.path.isfile(filepath)
    
    with open(filepath, "a") as f:
        if not file_exists:
            f.write("depth,temps_ms,pieces_noir,pieces_blanc,total_pieces,tour,capture\n")
        
        total = nb_noir + nb_white
        f.write(
            f"{depth},{elapsed*1000:.1f},"
            f"{nb_noir},{nb_white},{total},{tour_num},{int(capture_faite)}\n"
        )

def ia_vs_ia(depth_noir, depth_blanc, max_tours=200):
    local_obj = plateau()   # plateau indépendant
    local_obj.create_game()
    no_cap = 0
    t_num = 0
    current_color = noir

    for _ in range(max_tours):
        depth = depth_noir if current_color == noir else depth_blanc
        maximizing = (current_color == white)

        start = time.perf_counter()
        _, best = local_obj.minimax(depth, float('-inf'), float('+inf'), maximizing)
        elapsed = time.perf_counter() - start

        if not best:
            break

        bx, by, bpath = best
        capture_faite = False
        cx, cy = bx, by
        for step in bpath:
            cap = local_obj.apply_move(cx, cy, step[0], step[1])
            if cap:
                capture_faite = True
            no_cap = 0 if cap else no_cap + 1
            cx, cy = step[0], step[1]

        t_num += 1
        nb_noir, nb_white = local_obj.count_pieces()
        log_ia_performance(elapsed, depth, nb_noir, nb_white, t_num, capture_faite)

        if local_obj.is_draw(no_cap) or not local_obj.has_any_move(noir) or not local_obj.has_any_move(white):
            break

        current_color = white if current_color == noir else noir

def benchmark(parties_par_depth=30):
    for d in range(1, 9):
        print(f"Benchmark depth {d}...")
        for i in range(parties_par_depth):
            print(f"  partie {i+1}/{parties_par_depth}")
            ia_vs_ia(depth_noir=d, depth_blanc=d)
        print(f"  → depth {d} terminé")
    print("Benchmark complet !")

threading.Thread(target=benchmark, args=(30,), daemon=True).start()