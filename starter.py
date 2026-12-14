"""Project 2: Course Scheduling with Graph Coloring -- your code.

Fill in every TODO (replace `raise NotImplementedError()`). Keep the function names and
arguments so that run_checks.py can test them. Then run:
    python run_checks.py           # tests (handout example + random tests)
    python run_example.py          # full report for data/example.txt (or another input file)
    python run_experiment.py       # doubling experiment, CSV and plot in results/
"""

from p2_env import *


# ============================================================================
# Task 1 — Conflict graph with a hash table
# ============================================================================

def build_conflict_graph(courses):
    # Group courses by professor and student
    person_courses = {}
    neighbors = {}
    for course in courses:
        professor, students = courses[course]
        neighbors[course] = set()
        person_courses.setdefault(('professor', professor), []).append(course)
        for student in set(students):
            person_courses.setdefault(('student', student), []).append(course)

    # Connect every pair of courses that shares a person
    for group in person_courses.values():
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                a = group[i]
                b = group[j]
                neighbors[a].add(b)
                neighbors[b].add(a)

    adj = {}
    for course in neighbors:
        adj[course] = sorted(neighbors[course])
    return adj


def greedy_coloring(adj, order):
    colors = {}
    for course in order:
        used_slots = set()
        for neighbor in adj[course]:
            if neighbor in colors:
                used_slots.add(colors[neighbor])

        slot = 0
        while slot in used_slots:
            slot += 1
        colors[course] = slot
    return colors

# Add an item and move it up the heap
def _heap_push(heap, item):
    heap.append(item)
    index = len(heap) - 1
    while index > 0:
        parent = (index - 1) // 2
        if heap[parent] <= heap[index]:
            break
        heap[parent], heap[index] = heap[index], heap[parent]
        index = parent


# Remove the first item and move the new root down
def _heap_pop(heap):
    heap[0], heap[-1] = heap[-1], heap[0]
    best = heap.pop()
    index = 0
    while 2 * index + 1 < len(heap):
        child = 2 * index + 1
        right = child + 1
        if right < len(heap) and heap[right] < heap[child]:
            child = right
        if heap[index] <= heap[child]:
            break
        heap[index], heap[child] = heap[child], heap[index]
        index = child
    return best


def dsatur(adj):
    colors = {}
    order = []
    saturation = {}
    heap = []


    for course in adj:
        saturation[course] = set()
        _heap_push(heap, (0, -len(adj[course]), course))

    while heap:
        negative_sat, degree, course = _heap_pop(heap)
        if course in colors:
            continue
        if -negative_sat != len(saturation[course]):
            continue

        slot = 0
        while slot in saturation[course]:
            slot += 1
        colors[course] = slot
        order.append(course)

        # Update priorities when a neighbor gains a new used slot
        for neighbor in adj[course]:
            if neighbor in colors or slot in saturation[neighbor]:
                continue
            saturation[neighbor].add(slot)
            priority = (-len(saturation[neighbor]), -len(adj[neighbor]), neighbor)
            _heap_push(heap, priority)
    return colors, order


def exact_min_coloring(adj):
    vertices = list(adj)
    if not vertices:
        return 0, {}
    if len(vertices) > 12:
        raise ValueError('Maximum of 12 courses allowed')

    for max_slots in range(1, len(vertices) + 1):
        colors = {}

        def place(index, used_count):
            if index == len(vertices):
                return True
            course = vertices[index]
            used_slots = set()
            for neighbor in adj[course]:
                if neighbor in colors:
                    used_slots.add(colors[neighbor])

            # Try existing slots and at most one new slot
            for slot in range(min(max_slots, used_count + 1)):
                if slot in used_slots:
                    continue
                colors[course] = slot
                if place(index + 1, max(used_count, slot + 1)):
                    return True
                del colors[course]
            return False

        if place(0, 0):
            return max_slots, colors
    raise AssertionError('No valid schedule found')


# ============================================================================
# Full report (provided)
# ============================================================================

def analyze(source, draw=False):
    """Full report for a course file (or text): greedy, DSatur, and (for at most 12 courses) the exact minimum. Provided."""
    courses = read_courses(source)
    adj = build_conflict_graph(courses)
    m = sum(len(a) for a in adj.values()) // 2
    print(f"Courses: {len(adj)}, conflicts: {m}, average degree: {2 * m / max(1, len(adj)):.1f}")
    g = greedy_coloring(adj, list(courses))
    print(f"\nGreedy in input order: {slots_used(g)} slots")
    if len(adj) <= 12:
        print("  " + ", ".join(f"{c}->{g[c]}" for c in courses))
    print_schedule(g)
    d, order = dsatur(adj)
    print(f"\nDSatur: {slots_used(d)} slots")
    if len(adj) <= 12:
        print("  " + ", ".join(f"{c}->{d[c]}" for c in order))
    print_schedule(d)
    if len(adj) <= 12:
        k, _ = exact_min_coloring(adj)
        print(f"\nExact minimum: {k} slots")
    if draw:
        draw_coloring(adj, d, path="results/coloring.png", title="DSatur schedule")
    return adj, g, d
