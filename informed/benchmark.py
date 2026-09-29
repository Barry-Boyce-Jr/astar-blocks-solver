# Barry Boyce Jr
# CPSC 447
# Fall 2026
# 9/28/2026
# project2
# benchmark.py
# purpose: runs ucs, astar-naive, and astar-custom on every test problem and
#          writes the metrics to benchmark_results.csv
# assumption: a search that generates more than MAX_GENERATED nodes is stopped
#             and its metrics are recorded as "limit"

import csv
from parser import parse
from algorithms.astar import astar
from algorithms.heuristics import zero_heuristic, naive_heuristic, custom_heuristic

#the max nodes generated, can be changed, higher max nodes generated increases time for benchmark.py to finish running
MAX_GENERATED = 500000


# raised when a search generates more than MAX_GENERATED nodes
class SearchLimitReached(Exception):
    pass

# Function Name: limit_heuristic
# Description:   Wraps a heuristic so it counts its calls and stops the search
#                once MAX_GENERATED is passed; astar calls the heuristic once
#                per generated node, so the count equals nodes generated
# Parameters:    heuristic - function(state, problem_data) returning h(n)
# Return Value:  heuristic that raises SearchLimitReached past the limit
def limit_heuristic(heuristic):
    calls = 0

    def limited_heuristic(state, problem_data):
        #uses nonlocal so that calls is updated and not recreated
        nonlocal calls
        calls += 1

        #if too many nodes generated stop
        if calls > MAX_GENERATED:
            raise SearchLimitReached
        return heuristic(state, problem_data)

    return limited_heuristic

# Function Name: run_test
# Description:   Runs one search algorithm on a problem, stopping it once it
#                generates more than MAX_GENERATED nodes
# Parameters:    algorithm - "ucs", "astar-naive", or "astar-custom"
#                problem_data - dict returned by parse
# Return Value:  nodes generated, nodes expanded, peak frontier size, cost,
#                or "limit" for each if the search was stopped
def run_test(algorithm, problem_data):
    #picks heuristic 
    if algorithm == "ucs":
        heuristic = zero_heuristic
    elif algorithm == "astar-naive":
        heuristic = naive_heuristic
    elif algorithm == "astar-custom":
        heuristic = custom_heuristic

    #if stopped early from calls then return limit
    try:
        result = astar(problem_data, limit_heuristic(heuristic))
    except SearchLimitReached:
        return "limit", "limit", "limit", "limit"


    total_cost = result["total_cost"]
    if total_cost is None:
        cost = "failed"
    else:
        cost = total_cost

    return result["nodes_generated"], result["nodes_expanded"], result["peak_frontier_size"], cost

# all combinations of test files
# (series, blocks, table_size, max_height, weight_mode, problem count)
conditions = ([("scale", blocks, 4, 4, "wide", 2) for blocks in range(3, 11)] +
              [("table_size", 7, table_size, 4, "wide", 1) for table_size in (3, 5, 6)] +
              [("max_height", 7, 4, max_height, "wide", 1) for max_height in (3, 5, 7)] +
              [("weights", 7, 4, 4, weight_mode, 1) for weight_mode in ("equal", "light", "heavy", "one_heavy")])
algorithms = ["ucs", "astar-naive", "astar-custom"]

# loops through all test files & outputs results
with open("benchmark_results.csv", "w", newline="") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(["test_number", "series", "blocks", "table_size", "max_height", "weight_mode",
                     "algorithm", "nodes_generated", "nodes_expanded", "max_frontier_size", "total_path_cost"])
    test_number = 1
    for series, blocks, table_size, max_height, weight_mode, count in conditions:
        for _ in range(count):
            path = f"testing/blocks_{test_number}.txt"
            problem_data = parse(path)
            for algorithm in algorithms:
                nodes_generated, nodes_expanded, peak_frontier_size, cost = run_test(algorithm, problem_data)
                writer.writerow([test_number, series, blocks, table_size, max_height, weight_mode,
                                 algorithm, nodes_generated, nodes_expanded, peak_frontier_size, cost])
                print(f"{algorithm} search for blocks_{test_number}.txt complete")     # progress
            test_number += 1