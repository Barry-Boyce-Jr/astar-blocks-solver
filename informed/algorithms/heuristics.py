# Barry Boyce Jr
# CPSC 447
# Fall 2026
# 9/27/2026
# project2
# heuristics.py
# purpose: heuristic functions that estimate the remaining cost to the goal
# assumption: a block is misplaced if its (stack, height) differs from the goal

# Function Name: zero_heuristic
# Description:   Always estimates 0
# Parameters:    state - tuple of stacks
#                problem_data - dict returned by parse
# Return Value:  0
def zero_heuristic(state, problem_data):
    return 0

# Function Name: goal_positions
# Description:   Finds where each block belongs in the goal state
# Parameters:    goal - goal tuple of stacks
# Return Value:  dict mapping block ID to (stack index, height)
def goal_positions(goal):
    positions = {}
    for stack_index, stack in enumerate(goal):
        for height, block in enumerate(stack):
            positions[block] = (stack_index, height)
    return positions

# Function Name: naive_heuristic
# Description:   Sums the weights of blocks that are not in their goal position
# Parameters:    state - tuple of stacks
#                problem_data - dict returned by parse
# Return Value:  estimated cost to the goal
def naive_heuristic(state, problem_data):
    targets = goal_positions(problem_data["goal"])
    weights = problem_data["weights"]

    #checks blocks positions vs goal position 
    total = 0
    for stack_index, stack in enumerate(state):
        for height, block in enumerate(stack):
            if(stack_index, height) != targets[block]:
                total += weights[block]
    return total