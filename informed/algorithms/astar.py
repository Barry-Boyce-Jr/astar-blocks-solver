# Barry Boyce Jr
# CPSC 447
# Fall 2026
# 9/27/2026
# project2
# astar.py
# purpose: A* search with the spec's deterministic priority queue ordering
# assumption: closed states are not added to the fringe or counted 

import heapq
from state import Node, expand

# Function Name: is_goal
# Description:   Checks whether a state matches the goal state
# Parameters:    state - tuple of stacks
#                goal - goal tuple of stacks
# Return Value:  True if they match, otherwise False
def is_goal(state, goal):
    return state == goal

# Function Name: create_root
# Description:   Creates the root node from the initial state
# Parameters:    problem_data - dict returned by parse
# Return Value:  root Node with path cost 0 and depth 0
def create_root(problem_data):
    return Node(state=problem_data["initial"], parent=None, action=None, path_cost=0, depth=0)

# Function Name: astar
# Description:   Carries out the A* search from the initial state to the goal
# Parameters:    problem_data - dict returned by parse
#                heuristic - function(state, problem_data) returning h(n)
# Return Value:  dict with actions, nodes_generated, nodes_expanded,
#                peak_frontier_size, and total_cost
def astar(problem_data, heuristic):
    goal = problem_data["goal"]
    root = create_root(problem_data)

    closed = set()
    insertion_counter = 0
    h_cost = heuristic(root.state, problem_data)
    f_cost = root.path_cost + h_cost
    state_id = root.state

    fringe = [(f_cost, insertion_counter, h_cost, state_id)]
    fringe_nodes = {insertion_counter: root}
    nodes_generated = 1
    nodes_expanded = 0
    peak_frontier_size = 0

    #loops until the fringe is empty
    while fringe:
        peak_frontier_size = max(peak_frontier_size, len(fringe))
        popped_entry = heapq.heappop(fringe)
        entry_id = popped_entry[1]
        node = fringe_nodes.pop(entry_id)

        if node.state in closed:
            continue

        #if goal found, returns dict of actions path, total cost, and metrics.
        if is_goal(node.state, goal):
            return {
                "actions": node.get_path(),
                "nodes_generated": nodes_generated,
                "nodes_expanded": nodes_expanded,
                "peak_frontier_size": peak_frontier_size,
                "total_cost": node.path_cost,
            }

        #makes sure nodes are closed
        closed.add(node.state)
        nodes_expanded += 1

        #adds next possible moves to fringe, ordered by f_cost then insertion order
        children = expand(node, problem_data)
        for child in children:
            if child.state not in closed:
                nodes_generated += 1
                insertion_counter += 1
                h_cost = heuristic(child.state, problem_data)
                f_cost = child.path_cost + h_cost
                state_id = child.state
                new_entry = (f_cost, insertion_counter, h_cost, state_id)
                heapq.heappush(fringe, new_entry)
                fringe_nodes[insertion_counter] = child

    #search couldn't reach the goal
    return {
        "actions": None,
        "nodes_generated": nodes_generated,
        "nodes_expanded": nodes_expanded,
        "peak_frontier_size": peak_frontier_size,
        "total_cost": None,
    }