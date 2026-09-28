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
                if section == "INITIAL" and len(initial_lines) < table_size:
                    raise ValueError("blank line in INITIAL section, empty stacks must be '-'")
                if section == "GOAL" and len(goal_lines) < table_size:
                    raise ValueError("blank line in GOAL section, empty stacks must be '-'")
                continue
            line = line.strip()
            tuple_data = line.split()
            header = tuple_data[0]

            #sets table size & max height, or switches section
            if header in HEADERS:
                if header == "TABLE_SIZE":
                    table_size = int(tuple_data[1])
                elif header == "MAX_HEIGHT":
                    max_height = int(tuple_data[1])
                else:
                    section = header
            #adds data line to current section
            elif section == "WEIGHTS":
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

    return {
        "table_size": table_size,
        "max_height": max_height,
        "weights": weights,
        "initial": build_stacks(initial_lines),
        "goal": build_stacks(goal_lines)
    }