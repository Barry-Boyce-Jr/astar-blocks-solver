# Barry Boyce Jr
# CPSC 447
# Fall 2026
# 9/26/2026
# project2
# state.py
# purpose: get state of blocks
# assumption:  actions are written as MOVE(block, source, target)

class Node:
    # Function Name: __init__
    # Description:   Creates a search node
    # Parameters:    state - tuple of stacks
    #                parent - node this one was reached from
    #                action - move string that produced this node
    #                path_cost - total weight moved so far
    #                depth - number of moves from the start
    # Return Value:  none
    def __init__(self, state, parent=None, action=None, path_cost=0, depth=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.path_cost = path_cost
        self.depth = depth

    # Function Name: get_path
    # Description:   creates list of actions for final output
    # Parameters:    none
    # Return Value:  list of action strings
    def get_path(self):
        actions = []
        node = self   

        while node.parent is not None:
            actions.append(node.action)
            node = node.parent

        actions.reverse()
        return actions

# Function Name: can_move
# Description:   Checks whether the top block of one stack can legally move
#                onto another stack
# Parameters:    state - tuple of stacks
#                source - index of the stack to move from
#                target - index of the stack to move to
#                max_height - maximum blocks allowed in a stack
# Return Value:  True if the move is legal, otherwise False
def can_move(state, source, target, max_height):
    if source == target:
        return False
    elif len(state[source]) == 0:
        return False
    elif len(state[target]) >= max_height:
        return False
    return True

# Function Name: move
# Description:   Builds the new state after moving the top block of the
#                source stack onto the target stack
# Parameters:    state - tuple of stacks
#                source - index of the stack to move from
#                target - index of the stack to move to
# Return Value:  new tuple of stacks
def move(state, source, target):
    stacks = []
    for stack in state:
        stacks.append(list(stack))

    block = stacks[source].pop()
    stacks[target].append(block)

    new_state = []
    for stack in stacks:
        new_state.append(tuple(stack))
    return tuple(new_state)

# Function Name: expand
# Description:   Creates a child node for every legal move from a node, in
#                canonical order (block ID, then source, then target)
# Parameters:    node - node to expand
#                problem_data - dict returned by parse
# Return Value:  list of child nodes
def expand(node, problem_data):
    state = node.state
    max_height = problem_data["max_height"]
    weights = problem_data["weights"]

    #finds all moves
    moves = []
    for source in range(len(state)):
        for target in range(len(state)):
            #skips invalid moves
            if not can_move(state, source, target, max_height):
                continue

            block = state[source][-1]
            moves.append((block, source, target))

    #sorts moves by block, source, and target
    moves.sort()

    children = []
    for next_move in moves:
        block = next_move[0]
        source = next_move[1]
        target = next_move[2]

        #makes state
        new_state = move(state, source, target) 

        #prints current action
        action = f"MOVE({block}, {source}, {target})"  

        #creates new child node
        child = Node(
            state=new_state,
            parent=node,
            action=action,
            path_cost=node.path_cost + weights[block],
            depth=node.depth + 1,
        )

        #adds child node to list of possible moves
        children.append(child)

    #returns child nodes
    return children 