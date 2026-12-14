
# Project 2: Course Scheduling with Graph Coloring

CSCI 4100 - Introduction to Algorithms
Fall 2026

## Project Overview

The goal of this project is to create a course scheduling
system that prevents courses from being scheduled at the
same time if they share a professor or student.

We used graph coloring to solve this problem. Each course
represents a vertex, each conflict represents an edge,
and each color represents a time slot.

We implemented different algorithms to compare their
running times and determine how well they minimize the
number of time slots needed.

## Algorithms Implemented

### Task 1: Conflict Graph

We used a hash table to keep track of which courses each
professor and student is associated with. If two courses
share a professor or student, an edge is created between
them.

We used adjacency lists to store the conflicts and sets
to prevent duplicate edges.

### Task 2: Greedy Coloring

The greedy algorithm goes through each course in its
original input order. It checks the time slots that its
neighbors are already using and assigns the smallest
available slot.

This algorithm is fast, but it does not always find the
minimum number of time slots.

### Task 3: DSatur

DSatur works similarly to greedy coloring, but it selects
courses based on their saturation instead of their
original input order.

If two courses have the same saturation, the course with
the higher degree is selected. If there is still a tie,
the course with the smaller ID is selected.

We also implemented a custom binary heap to make
selecting courses more efficient.

### Task 4: Exact Minimum Coloring

For this algorithm, we used recursive backtracking to
find the minimum number of time slots.

The algorithm starts with one slot and increases the
number of slots until it finds a valid schedule. If an
assignment does not work, it goes back and tries another
possible assignment.

This algorithm guarantees the minimum number of slots,
but it is limited to 12 courses because of how quickly
the number of possible combinations increases.

## Requirements

- Python 3
- Matplotlib

## Setup Instructions

Create a virtual environment:

    python3 -m venv .venv

Activate the virtual environment on macOS:

    source .venv/bin/activate

Install Matplotlib:

    python -m pip install matplotlib

## How to Run the Project

Run the professor's provided tests:

    python run_checks.py

Run the additional unit tests:

    python run_extra_tests.py -v

Run the required six-course example:

    python run_example.py

Run the 40-course example:

    python run_example.py data/random_40.txt

Run the performance experiments:

    python run_experiment.py

## Project Files

- starter.py: Contains all four implemented algorithms.
- p2_env.py: Contains the provided supporting functions.
- run_checks.py: Tests the required algorithms.
- run_extra_tests.py: Contains our additional test cases.
- run_example.py: Runs the course scheduling examples.
- run_experiment.py: Compares algorithm performance.
- data/: Contains the course input files.
- results/: Contains the generated results and graphs.

## Testing

All four of the provided test groups passed.

We also created five additional test cases to make sure
the algorithms could handle different situations:

- An empty graph
- Courses with no conflicts
- Courses that all conflict with each other
- Courses that share the same professor
- Courses that share multiple students

All five additional tests passed.

## Example Results

The required example contains six courses and six
conflicts.

| Algorithm | Time Slots |
|-----------|------------|
| Greedy    | 3          |
| DSatur    | 2          |
| Exact     | 2          |

The results matched the expected output provided in the
project instructions.


## Performance Experiment

We tested greedy coloring and DSatur using six different
input sizes, starting with 625 courses and increasing
to 20,000 courses. Each input size was double the
previous size.

The average degree of the graphs ranged from 10.5 to 10.6.
Each input size was timed three times, and the average
running time was recorded.

| Courses | Greedy (ms) | DSatur (ms) | Greedy Slots | DSatur Slots |
|---------|-------------|-------------|--------------|--------------|
| 625     | 0.7         | 12.1        | 8            | 7            |
| 1250    | 1.5         | 62.8        | 10           | 7            |
| 2500    | 3.4         | 61.7        | 9            | 7            |
| 5000    | 5.1         | 129.1       | 9            | 9            |
| 10000   | 11.1        | 273.8       | 10           | 10           |
| 20000   | 43.9        | 688.8       | 11           | 11           |

Greedy coloring was faster for all six input sizes.
DSatur used fewer time slots for three of the input
sizes and used the same number of slots for the
remaining three.

We also tested all three coloring algorithms on ten
smaller graphs containing 12 courses each.

Greedy coloring found the minimum number of slots in
5 out of 10 cases, while DSatur found the minimum in
9 out of 10 cases.

These results show that DSatur can provide a better
schedule, but it requires more processing time.

The running times may be different depending on the
computer used to run the experiment.

The generated results can be found in:

- results/experiment.csv
- results/experiment.png
- results/coloring.png

## Conclusion

Based on our results, greedy coloring was the fastest
algorithm for all six input sizes. However, DSatur was
able to use fewer time slots in some cases.

The exact minimum algorithm was able to guarantee the
best solution, but it was not practical for larger inputs.

Overall, this project helped us understand how different
algorithms can solve the same problem while having
different advantages and disadvantages. It also showed
us that the fastest algorithm does not always provide
the best solution.
