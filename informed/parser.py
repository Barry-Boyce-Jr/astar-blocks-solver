# Barry Boyce Jr
# CPSC 447
# Fall 2026
# 9/24/2026
# project2
# parser.py
# purpose: reads and parses blocks problem file into problem data
# assumption: weights are non-negative, blank lines between sections are fine, but blank lines in place of a stack wil trigger parsing error

HEADERS = {
    "TABLE_SIZE",
    "MAX_HEIGHT",
    "WEIGHTS",
    "INITIAL",
    "GOAL"
}


# Function Name: build_stacks
# Description:   Converts stack lines into a state, turning each line into a
#                stack of blocks ordered bottom to top, with "-" as an empty
#                stack
# Parameters:    lines - list of stack lines, one per stack
# Return Value:  tuple of stacks, each a tuple of block IDs
#                e.g. (("A", "B"), ("C",), ())
def build_stacks(lines):
    stacks = []
    for line in lines:
        #"-" is an empty stack
        if line == '-':
            stacks.append(())
        else:
            stacks.append(tuple(line.split()))
    return tuple(stacks)

# Function Name: validate
# Description:   Checks problem_data to ensure non-legal answers gracefully return error to avoid crashes
# Parameters:    problem_data - dict built by parse
# Return Value:  none, raises ValueError if the problem is invalid
def validate(problem_data):
    table_size = problem_data["table_size"]
    max_height = problem_data["max_height"]
    weights = problem_data["weights"]


    if table_size is None or max_height is None:
        raise ValueError("TABLE_SIZE and MAX_HEIGHT must be given")
    
    #checks each state's stack count, stack heights, and blocks
    block_sets = []
    for name in ("initial", "goal"):
        state = problem_data[name]
        if len(state) != table_size:
            raise ValueError(f"{name} has {len(state)} stacks, expected {table_size}")

        blocks = []
        for stack in state:
            if len(stack) > max_height:
                raise ValueError(f"{name} has a stack taller than {max_height}")
            blocks.extend(stack)

        if len(blocks) != len(set(blocks)):
            raise ValueError(f"{name} has a duplicate block")
        for block in blocks:
            if block not in weights:
                raise ValueError(f"block {block} has no weight")
        block_sets.append(set(blocks))

    if block_sets[0] != block_sets[1]:
        raise ValueError("initial and goal must contain the same blocks")

# Function Name: parse
# Description:   Reads a blocks world problem file line by line, sorting each
#                line into settings, weights, or stacks based on the section it
#                falls under, and returns the parsed problem
# Parameters:    input - path to input file
# Return Value:  dict:
#                "table_size": table_size,
#                "max_height": max_height,
#                "weights": weights,
#                "initial": build_stacks(initial_lines),
#                "goal": build_stacks(goal_lines)
def parse(input):
    #initialize problem data
    table_size = None
    max_height = None
    weights = {}
    initial_lines = []
    goal_lines = []
    section = None

    with open(input, "r") as file:
        for line in file:
            if not line.strip():
                if section == "INITIAL" and table_size is not None and len(initial_lines) < table_size:
                    raise ValueError("blank line in INITIAL section, empty stacks must be '-'")
                if section == "GOAL" and table_size is not None and len(goal_lines) < table_size:
                    raise ValueError("blank line in GOAL section, empty stacks must be '-'")
                continue
            line = line.strip()
            tuple_data = line.split()
            header = tuple_data[0]

            #sets table size & max height, or switches section
            if header in HEADERS:
                if (header == "TABLE_SIZE" or header == "MAX_HEIGHT") and len(tuple_data) != 2:
                    raise ValueError(f"{header} must be followed by one number")
                if header == "TABLE_SIZE":
                    table_size = int(tuple_data[1])
                elif header == "MAX_HEIGHT":
                    max_height = int(tuple_data[1])
                else:
                    section = header
            #adds data line to current section
            elif section == "WEIGHTS":
                if len(tuple_data) != 2:
                    raise ValueError(f"weight line '{line}' must be a block and a number")
                weight = int(tuple_data[1])
                if weight < 0:
                    raise ValueError(f"Weight of {header} can't be negative")
                weights[header] = weight
            elif section == "INITIAL":
                initial_lines.append(line)
            elif section == "GOAL":
                goal_lines.append(line)
            #data line before any section
            else:
                raise ValueError(f"{line} is an unexpected line")

#builds problem data and checks it's valid before returning
    problem_data = {
        "table_size": table_size,
        "max_height": max_height,
        "weights": weights,
        "initial": build_stacks(initial_lines),
        "goal": build_stacks(goal_lines)
    }
    validate(problem_data)
    return problem_data
