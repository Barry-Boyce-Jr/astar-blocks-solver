Barry Boyce Jr
CPSC 447
Fall 2026
Project 2
9/28/2026
purpose: gives instructions how to run code, gives credit, and explains designs choices and results

REQUIREMENTS
    Python 3

HOW TO RUN
    1. navigate to informed directory `project2\informed`
    2. enter CLA `python main.py <ucs|astar-naive|astar-custom> testing/blocks_1.txt output.txt results.csv`
        (this can be recreated with any file from testing dir)
        (output.txt gets one MOVE(block, source, target) per line, located in informed dir)
        (results.csv will be recreated each run, located in informed dir)
    3. enter CLA `python benchmark.py`
        (benchmark_results.csv will be recreated each run, located in informed dir)
        (this runs ucs, astar-naive, and astar-custom against all 26 test problems in testing)
        (any search that generates more than MAX_GENERATED = 500,000 nodes is stopped and recorded as limit, this can be changed by changing the value of MAX_GENERATED in benchmark.py. This will result in longer times)

CREDIT
    Chapter 4 Lecture notes used as guide for A* search, admissibility and consistency 
    project 1 (Maze Generator)used  as the starting structure for the A* search loop (from its UCS),
    the Node class, main.py, benchmark.py, and the parser
    Dr. Schwesinger's reference.exe used to check output and metrics
    Claude AI assisted with reviewing code against the reference and rubric, input validation in parser, the benchmark node limit, and README table layouts/ theoretical concepts. 
    Claude AI fully wrote test files found in  `project2\informed\testing`


STATE-SPACE DESIGN
   The state space was built off of the Project 1 maze search, so most of it carries over and is only
   summarized here. Like Project 1, each state is stored in a Node (state, parent, action, path_cost, depth),
   the list of moves written to output.txt is rebuilt by following parent links back from the goal to the
   start, states are tuples so they can go in the closed set, and a state that was already expanded is skipped
   when it comes off the frontier. The search loop is the same as the Project 1 UCS, except nodes are ordered
   by f(n) = g(n) + h(n) instead of just the path cost.

   the state is a tuple of stacks, where each stack is a tuple of blocks from bottom to top. For example, the starting
   state in input.txt is (("A", "B"), ("C",), ("D",)), and an empty stack is (). The position of each inner
   tuple is its stack number, so stack 0 is the first line under INITIAL. Tuples are used for the same reason
   frozenset was used in Project 1, since Python only lets you put things that can't be changed into a set.
   Two paths that end up with the same blocks in the same places always make the same tuple, so the state can
   also be used as the state_id in the priority queue, which the assignment requires to be a string or tuple.

   path_cost is the total weight of every block moved so far, since moving a block costs that block's weight.
   Only the top block of a stack can move, it can't move onto the stack it's already on, and it can only move
   onto a stack that isn't full (fewer than MAX_HEIGHT blocks).
   Moves are always tried in the same order, sorted by block, then by the stack it moves from, then by the
   stack it moves to, so that results match the reference file provided.

   The priority queue works like the Project 1 UCS heap with a tie breaker, but every entry is now the
   assignment's tuple (f_cost, insertion_counter, h_cost, state_id). insertion_counter goes up by 1 every time
   something is added, so when two entries have the same f, the one added first comes out first. The node
   can't go inside that tuple anymore, so each node is kept in a separate dict, fringe_nodes, looked up by its
   counter. Nodes generated counts the start node plus every child added to the frontier (children that were
   already expanded aren't added or counted), nodes expanded counts every node taken off the frontier and
   expanded (so the goal isn't counted), and peak frontier size is the largest the frontier gets. These were
   checked against reference.exe, where running astar-naive on input.txt gives the exact same 6 moves and the
   exact same results (87 generated, 31 expanded, 50 peak frontier, 30 total path cost).

HEURISTIC DESIGN
   All three algorithms use the same astar(problem_data, heuristic) function, only the heuristic changes. ucs
   uses h(n) = 0. astar-naive adds up the weights of the blocks that aren't in their goal spot (same stack and
   same height as in the goal). astar-custom adds up the weights of the blocks that aren't in their goal spot,
   plus every block sitting above one of them.

   The naive heuristic treats a block as done if it's in its goal spot, even if something under it is wrong.
   For example, if the goal for stack 0 is C A but stack 0 is currently D A, block A is already in its goal
   spot, so naive doesn't count it. But D has to leave stack 0, and D can't move until A is moved off of it,
   so A has to move at least once too. The custom heuristic fixes this by going up each stack from the bottom.
   A block only counts as correct if it's in its goal spot and every block under it is also correct. Once one
   block in a stack is wrong, every block above it is wrong too, and custom adds up the weights of all the
   blocks that aren't correct. 
   h_custom(n) = the sum of weight(b) for every block b that isn't
        correct in state n.

   The custom heuristic only counts blocks that really have to move before the goal can be reached. A block
   out of its goal spot has to move, and a block in its goal spot but above a wrong block has to move too,
   since the wrong block can't leave until everything above it is gone. Each move costs the moved block's
   weight, so the real cost is never less than what custom adds up, meaning it never overestimates
   (admissible).

   It also never drops too fast from one step to the next (consistent). A move only changes the top block of
   one stack, and every other block keeps the same blocks under it, so only the moved block can stop being
   counted. The estimate can drop by at most that block's weight, which is exactly what the move cost. Naive
   works the same way, since one move only changes one block's spot. Because both are consistent, astar.py
   never has to reopen an expanded node, which keeps A* finding the cheapest path with less work.
    
SEARCH ANALYSIS
    Test problems (limit = the search generated more than 500,000 nodes and was stopped)
    | Series     | Tests | What changes                                     | Fixed                            |
    |------------|-------|--------------------------------------------------|----------------------------------|
    | scale      | 1-16  | 3 to 10 blocks, 2 problems each                  | 4 stacks, height 4, weights 1-20 |
    | table size | 17-19 | 3, 5, or 6 stacks                                | 7 blocks, height 4, weights 1-20 |
    | max height | 20-22 | height 3, 5, or 7                                | 7 blocks, 4 stacks, weights 1-20 |
    | weights    | 23-26 | all 1, 1-5, 1-100, or all 1 with one block of 50 | 7 blocks, 4 stacks, height 4     |

    Table 1. Scale — Nodes Generated & Nodes Expanded vs. Block Count (4 stacks, height 4)
    | Test # | Blocks | UCS Generated | UCS Expanded | Naive Generated | Naive Expanded | Custom Generated | Custom Expanded |
    |--------|--------|---------------|--------------|-----------------|----------------|------------------|-----------------|
    | 1      | 3      | 355           | 113          | 136             | 32             | 136              | 32              |
    | 2      | 3      | 134           | 31           | 23              | 3              | 23               | 3               |
    | 3      | 4      | 2,582         | 663          | 250             | 38             | 208              | 31              |
    | 4      | 4      | 2,774         | 743          | 234             | 37             | 234              | 37              |
    | 5      | 5      | 21,657        | 5,213        | 1,520           | 257            | 1,486            | 251             |
    | 6      | 5      | 3,185         | 601          | 34              | 4              | 34               | 4               |
    | 7      | 6      | 157,414       | 34,488       | 2,579           | 373            | 1,946            | 273             |
    | 8      | 6      | 192,896       | 45,909       | 8,150           | 1,350          | 7,164            | 1,168           |
    | 9      | 7      | limit         | limit        | 7,013           | 1,118          | 4,679            | 774             |
    | 10     | 7      | limit         | limit        | 1,932           | 277            | 995              | 151             |
    | 11     | 8      | limit         | limit        | 32,275          | 5,015          | 24,443           | 3,838           |
    | 12     | 8      | limit         | limit        | 4,370           | 599            | 2,094            | 270             |
    | 13     | 9      | limit         | limit        | 111,672         | 17,474         | 60,189           | 9,343           |
    | 14     | 9      | limit         | limit        | 46,643          | 7,335          | 12,084           | 1,890           |
    | 15     | 10     | limit         | limit        | 18,687          | 3,072          | 11,496           | 1,854           |
    | 16     | 10     | limit         | limit        | limit           | limit          | limit            | limit           |

    Table 2. Scale — Peak Frontier Size vs. Block Count (4 stacks, height 4)
    | Test # | Blocks | UCS Frontier | Naive Frontier | Custom Frontier |
    |--------|--------|--------------|----------------|-----------------|
    | 1      | 3      | 152          | 75             | 75              |
    | 3      | 4      | 988          | 203            | 170             |
    | 5      | 5      | 7,516        | 842            | 812             |
    | 7      | 6      | 63,511       | 1,974          | 1,527           |
    | 8      | 6      | 58,107       | 5,054          | 4,542           |
    | 11     | 8      | limit        | 22,191         | 16,654          |
    | 13     | 9      | limit        | 75,752         | 40,682          |
    | 14     | 9      | limit        | 32,413         | 8,044           |

    Table 3. Table Size — Nodes Expanded & Peak Frontier (7 blocks, height 4)
    | Test # | Stacks | UCS Expanded | UCS Frontier | Naive Expanded | Naive Frontier | Custom Expanded | Custom Frontier |
    |--------|--------|--------------|--------------|----------------|----------------|-----------------|-----------------|
    | 17     | 3      | 18,119       | 14,381       | 527            | 892            | 395             | 676             |
    | 18     | 5      | 38,751       | 227,748      | 49             | 601            | 47              | 573             |
    | 19     | 6      | limit        | limit        | 20             | 435            | 19              | 412             |

    Table 4. Max Height — Nodes Expanded & Peak Frontier (7 blocks, 4 stacks)
    | Test # | Height | UCS Expanded | Naive Expanded | Naive Frontier | Custom Expanded | Custom Frontier |
    |--------|--------|--------------|----------------|----------------|-----------------|-----------------|
    | 20     | 3      | limit        | 2,695          | 8,474          | 1,401           | 4,482           |
    | 21     | 5      | limit        | 3,740          | 16,661         | 3,100           | 13,596          |
    | 22     | 7      | limit        | 976            | 5,554          | 623             | 3,557           |

    Table 5. Weights — Nodes Expanded & Peak Frontier (7 blocks, 4 stacks, height 4)
    | Test # | Weights | UCS Expanded | Naive Expanded | Naive Frontier | Custom Expanded | Custom Frontier |
    |--------|---------|--------------|----------------|----------------|-----------------|-----------------|
    | 23     | all 1   | limit        | 2,350          | 11,669         | 1,543           | 7,710           |
    | 24     | 1-5     | limit        | 787            | 4,305          | 484             | 2,490           |
    | 25     | 1-100   | limit        | 77             | 483            | 69              | 422             |
    | 26     | one 50  | limit        | 2,295          | 10,290         | 1,726           | 8,321           |

    From Table 1 we can see how much the heuristics cut down the search. On every test UCS finished, naive A*
    expanded between 3.5x (test 1) and 150x (test 6) fewer nodes than UCS, and in the scale tests UCS can't finish
    at all starting at 7 blocks, while both A* versions keep solving problems up to 10 blocks. UCS has no idea
    where the goal is, so it expands everything cheaper than the goal before reaching it, while A* only expands
    nodes where f = g + h is less than the cheapest path cost. Table 3, test 18, is the biggest gap, where UCS
    expands 38,751 nodes and naive A* only expands 49 (about 790x fewer) for the same cost of 42.

    Table 1 also shows custom pulling further ahead of naive as the number of blocks goes up. With 3 blocks the
    two expand the exact same number of nodes (tests 1 and 2), since with so few blocks one rarely ends up in its
    goal spot on top of a wrong one. From 7 blocks up, custom expands between 23% (test 11) and 74% (test 14)
    fewer nodes than naive. Test 14 is the biggest difference, where naive expands 7,335 nodes and custom only
    1,890 (about 3.9x fewer). More blocks means taller stacks and more chances for a block to be in the right spot
    but on top of a wrong one, which is exactly what naive misses and custom counts. Across every test both
    finished, custom expanded 29,326 nodes total vs. naive's 50,500 (about 42% fewer), and it never expanded more
    than naive on any test.

    Table 1 doesn't go up evenly, test 6 (5 blocks) only needs 4 expansions with either heuristic while test 5
    (also 5 blocks) needs over 250. This is because each test is a different random problem, and some random goals
    happen to be only a few moves away from the start. Having two problems per size helps show this, but the
    overall trend is still clear.

    Table 3 shows the number of stacks affecting UCS and A* in opposite ways, although each stack count is a
    different random problem, so this is only a rough trend. UCS gets worse with more stacks (18,119 expanded at 3
    stacks, 38,751 at 5, and limit at 6), since every extra stack gives each top block more places to move. A*
    gets better (527, then 49, then 20 for naive), most likely because the extra empty space makes these goals
    easier to reach and the heuristics closer to the real cost, so A* goes almost straight to the goal. Table 4
    shows no clear trend with height, most likely because each height is a different random problem and how the
    blocks happen to be arranged matters more than the height limit.

    Table 5 shows that which blocks are heavy matters more than how big the weights are. Test 25 (weights 1-100)
    was the easiest of the four for both heuristics (77 and 69 expanded), most likely because very different
    weights make different paths cost very different amounts, so far fewer nodes tie below the cheapest cost. Test
    23 (all weights 1) was the hardest of the four for naive (2,350 expanded), most likely because every move
    costs the same, so lots of different paths end up with similar f values. Custom still expanded fewer nodes
    than naive on all four.

    Test 16 is the only test where both A* versions hit the limit. When MAX_GENERATED is raised to 2,000,000,
    custom solves it after generating 1,563,756 nodes while naive still hits the limit (it needs over 3,000,000),
    which is another case of the stronger heuristic finishing where the weaker one runs out of room. (This can be
    replicated by changing MAX_GENERATED TO 2000000 in benchmark.py)

THEORETICAL VS. EMPIRICAL COMPLEXITY
    The Chapter 4 lecture notes say A*'s time grows exponentially with how far off the heuristic is, it keeps
    every node in memory, and it only expands nodes with f(n) up to the cheapest path cost.

    The branching factor (the most children a node can have) is TABLE_SIZE × (TABLE_SIZE - 1), since the top
    block of each stack can move onto any of the other stacks, which is 12 for 4 stacks. The number of
    possible arrangements also grows very fast with the number of blocks, as shown in Table 6.

        Table 6. Possible Arrangements vs. Block Count (4 stacks, height 4)
        | Blocks | Possible Arrangements |
        |--------|-----------------------|
        | 5      | 6,240                 |
        | 6      | 48,960                |
        | 7      | 403,200               |
        | 8      | 3,427,200             |
        | 9      | 29,030,400            |
        | 10     | 246,758,400           |

    UCS is A* with h = 0, so it gets no help and ends up expanding almost everything cheaper than the goal. At
    6 blocks, tests 7 and 8 expanded 34,488 and 45,909 nodes out of only 48,960 possible arrangements (70% to
    94%), and from 7 blocks up the scale tests hit the 500,000 limit. Naive and custom still grow
    exponentially since they underestimate, but much slower, custom only expanded 1,890 nodes on test 14 even
    though 9 blocks has over 29 million arrangements.

    Memory is the bottleneck since every generated node stays in memory. UCS's peak frontier reached
    227,748 on test 18 compared to 601 for naive, which is even more than the 38,751 nodes UCS expanded. This
    is because a new child is only checked against the closed set, so the same state can be added to the
    frontier many times before it's expanded. This is why the node limit was needed for the larger tests.

    Naive falls behind on heavier setups because it counts a block in its goal spot as 0 even when it's
    sitting on a wrong block and still has to move. The heavier those blocks are, the further off naive's
    estimate is, so it expands more nodes. Custom counts those blocks, which is why it does best on the tall,
    many-block problems, like test 14 where naive expanded 7,335 nodes and custom only 1,890 (74% fewer).

OPTIMALITY EVALUATION
        Table 7. Total Path Cost (UCS vs. Naive vs. Custom)
        | Test # | Series               | UCS Cost | Naive Cost | Custom Cost |
        |--------|----------------------|----------|------------|-------------|
        | 1      | scale, 3 blocks      | 62       | 62         | 62          |
        | 3      | scale, 4 blocks      | 58       | 58         | 58          |
        | 5      | scale, 5 blocks      | 73       | 73         | 73          |
        | 7      | scale, 6 blocks      | 90       | 90         | 90          |
        | 8      | scale, 6 blocks      | 93       | 93         | 93          |
        | 11     | scale, 8 blocks      | limit    | 154        | 154         |
        | 14     | scale, 9 blocks      | limit    | 98         | 98          |
        | 17     | table size, 3 stacks | 109      | 109        | 109         |
        | 18     | table size, 5 stacks | 42       | 42         | 42          |
        | 23     | weights, all 1       | limit    | 11         | 11          |
        | 25     | weights, 1-100       | limit    | 384        | 384         |
        | 26     | weights, one 50      | limit    | 60         | 60          |

    Table 7 shows that all three algorithms find the exact same path cost on every test where they finish, and
    this holds for every test in benchmark_results.csv (test 16 is the only one none of them finished). UCS always
    finds the cheapest path since it always expands the cheapest node first, so naive and custom matching UCS on
    all 10 tests UCS finished shows that both heuristics never overestimate in practice and never led the search
    to a more expensive path. On the tests UCS couldn't finish, naive and custom still match each other on every
    cost.

    The weights tests also show how the weights change the plan. In test 23 every block weighs 1, so the cost of
    11 is just the number of moves, and the cheapest plan is simply the shortest one. In test 26 every block
    weighs 1 except block C, which weighs 50. The cheapest plan (from `python main.py astar-custom
    testing/blocks_26.txt output.txt results.csv`) costs 60, which is C moved exactly once (50) plus 10 moves of
    light blocks (1 each). The plan takes 11 moves, but only one of them moves the heavy block, since with weights
    the search cares about how much weight gets moved, not how many moves it takes.