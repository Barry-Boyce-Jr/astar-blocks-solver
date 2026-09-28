# Barry Boyce Jr
# CPSC 447
# Fall 2026
# 9/24/2026
# project2
# main.py
# purpose: runs search on block problem and writes actions to output and result file 
# assumption: if no plan is found the output file is left empty

import sys
from parser import parse
from algorithms.astar import astar
from algorithms.heuristics import zero_heuristic, naive_heuristic, custom_heuristic
import csv


#error if usage incorrect
if len(sys.argv) != 5:
    print("Usage: python main.py <ucs|astar-naive|astar-custom> <input_file> <output_file> <result_file>")
    sys.exit(1)

#saves cla
algorithm = sys.argv[1]
input_file = sys.argv[2]
output_file = sys.argv[3]
result_file = sys.argv[4]


#error for algorithm cla
if algorithm != "ucs" and algorithm != "astar-naive" and algorithm != "astar-custom":
    print("algorithm must be 'ucs', 'astar-naive' or 'astar-custom'")
    sys.exit(1)

#parses blocks problem, exits if the input file is invalid
try:
    problem_data = parse(input_file)
except (OSError, ValueError) as error:
    print(f"Invalid input file: {error}", file=sys.stderr)
    sys.exit(1)

#all searches
if algorithm == "ucs":
    result = astar(problem_data, zero_heuristic)
elif algorithm == "astar-naive":
    result = astar(problem_data, naive_heuristic)
elif algorithm == "astar-custom":
    result = astar(problem_data, custom_heuristic)

#writes actions to output_file
with open(output_file, "w") as output:
    if result["actions"] is not None:
        for action in result["actions"]:
            output.write(action + "\n")

#writes to results file
with open(result_file, "w", newline="") as csvfile:
    writer = csv.writer(csvfile, lineterminator="\n")
    writer.writerow(["algorithm", "nodes_generated", "nodes_expanded", "max_frontier_size", "total_path_cost"])

    #if no solution cost is none
    if result["total_cost"] is not None:
        cost = result["total_cost"]
    else:
        cost = "failed"

    writer.writerow([algorithm, result["nodes_generated"], result["nodes_expanded"], result["peak_frontier_size"], cost])

#if no path found
if result["actions"] is None:
    print("No solution found", file=sys.stderr)
    sys.exit(1)