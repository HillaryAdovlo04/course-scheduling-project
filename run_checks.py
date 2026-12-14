"""Run all tests: python run_checks.py"""
from p2_env import *
from starter import *

check_task1(build_conflict_graph)

check_task2(build_conflict_graph, greedy_coloring)

check_task3(build_conflict_graph, dsatur)

check_task4(exact_min_coloring)
