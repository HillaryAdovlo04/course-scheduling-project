"""Doubling experiment: python run_experiment.py (writes results/*.csv and results/*.png)"""
from p2_env import *
from starter import *

SIZES = [625, 1250, 2500, 5000, 10000, 20000]
if QUICK:
    SIZES = [200, 400]


def make_input(n):
    adj = build_conflict_graph(generate_courses(n, seed=n))
    return adj, list(adj)


rows = doubling_experiment({"greedy (input order)": lambda data: greedy_coloring(data[0], data[1]),
                            "DSatur": lambda data: dsatur(data[0])},
                           SIZES, make_input)
save_csv(rows, "results/experiment.csv")
plot_doubling(rows, "Project 2: coloring time", "results/experiment.png")

try:
    print(f"\n{'n':>8} {'avg degree':>11} {'greedy slots':>13} {'DSatur slots':>13}")
    for n in SIZES:
        adj, order = make_input(n)
        deg = sum(len(a) for a in adj.values()) / n
        print(f"{n:>8} {deg:>11.1f} {slots_used(greedy_coloring(adj, order)):>13} {slots_used(dsatur(adj)[0]):>13}")
except NotImplementedError:
    print("⏳ Finish Tasks 1-3 first.")

try:
    print(f"{'seed':>5} {'conflicts':>10} {'greedy':>7} {'DSatur':>7} {'exact':>6}")
    for seed in range(10):
        adj = build_conflict_graph(generate_courses(12, avg_degree=5, seed=seed))
        m = sum(len(a) for a in adj.values()) // 2
        print(f"{seed:>5} {m:>10} {slots_used(greedy_coloring(adj, list(adj))):>7} "
              f"{slots_used(dsatur(adj)[0]):>7} {exact_min_coloring(adj)[0]:>6}")
except NotImplementedError:
    print("⏳ Finish Tasks 1-4 first.")
