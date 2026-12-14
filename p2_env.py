"""
Environment code for the CSCI 4100 group project (provided by the instructor).

You do not need to change this file. Your own code goes in starter.py
(or in the notebook cells marked TODO). This file gives you:
  * input readers and random data generators (fixed seeds, any size),
  * checkers that test your functions (the handout example + random tests),
  * timing helpers for the doubling experiment, and plotting helpers.
"""
import os, sys, io, csv, math, time, random, threading, contextlib

QUICK = os.environ.get("KIT_QUICK") == "1"     # smaller experiments (used only to test this kit)


def check(name, test):
    """Run one group of tests and print a one-line status."""
    try:
        run_with_big_stack(test)
        print(f"✅ {name}: all tests passed")
        return True
    except NotImplementedError:
        print(f"⏳ {name}: not implemented yet (finish the TODOs this test uses)")
    except AssertionError as e:
        print(f"❌ {name}: {e}")
    except Exception as e:
        print(f"❌ {name}: {type(e).__name__}: {e}")
    return False


def run_with_big_stack(fn, *args, **kwargs):
    """Call fn(*args, **kwargs) in a thread with a large stack, so that deep recursion
    (for example a recursive DFS on 10^5 vertices) does not crash Python."""
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 1_000_000))
    box = {}

    def target():
        try:
            box["value"] = fn(*args, **kwargs)
        except BaseException as e:            # re-raised in the caller below
            box["error"] = e

    old = None
    for mb in (512, 256, 64):                 # some systems refuse very large thread stacks
        try:
            old = threading.stack_size(mb * 1024 * 1024)
            break
        except (ValueError, RuntimeError):
            continue
    try:
        t = threading.Thread(target=target)
        t.start()
        t.join()
    finally:
        if old is not None:
            threading.stack_size(old)
    if "error" in box:
        raise box["error"]
    return box.get("value")


def capture_output(fn, *args, **kwargs):
    """Run fn and return everything it printed, as a string."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn(*args, **kwargs)
    return buf.getvalue()


def doubling_experiment(methods, sizes, make_input, repeat=3, max_size=None, prepare=None, label="n"):
    """Time every method on every input size and print a doubling table.

    methods   : dict  name -> function(input)
    sizes     : list of input sizes (each one double the previous one)
    make_input: function n -> input (made once per size, not timed)
    repeat    : number of runs per size; the table shows the average
    max_size  : dict  name -> largest size to run that method (for slow methods)
    prepare   : function input -> argument passed to each run (not timed), e.g. list
                to give every run a fresh copy when a method changes its input
    Returns a list of rows {n, method, seconds} for save_csv / plot_doubling.
    """
    max_size = max_size or {}
    prepare = prepare or (lambda data: data)
    names = list(methods)
    print(f"{label:>10} | " + " | ".join(f"{name:>26}" for name in names))
    print("-" * (12 + 29 * len(names)))
    rows, prev = [], {}
    for n in sizes:
        try:
            data = run_with_big_stack(make_input, n)
        except NotImplementedError:
            print(f"{n:>10} | " + " | ".join(f"{'(not implemented)':>26}" for _ in names))
            continue
        cells = []
        for name in names:
            if n > max_size.get(name, float("inf")):
                cells.append(f"{'(skipped: too slow)':>26}")
                continue
            try:
                total = 0.0
                for _ in range(repeat):
                    arg = prepare(data)
                    t0 = time.perf_counter()
                    run_with_big_stack(methods[name], arg)
                    total += time.perf_counter() - t0
            except NotImplementedError:
                cells.append(f"{'(not implemented)':>26}")
                continue
            t = total / repeat
            ratio = ""
            if name in prev and prev[name][0] * 2 == n and prev[name][1] > 0:
                ratio = f"x{t / prev[name][1]:.2f}"
            prev[name] = (n, t)
            rows.append({"n": n, "method": name, "seconds": t})
            cells.append(f"{t * 1000:>14.1f} ms {ratio:>8}")
        print(f"{n:>10} | " + " | ".join(cells), flush=True)
    return rows


def save_csv(rows, path):
    """Save experiment rows (list of dicts) as a CSV file for your report."""
    if not rows:
        return
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("saved", path)


def _plt():
    import matplotlib
    if "ipykernel" not in sys.modules:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def _finish(plt, path):
    if path:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        plt.savefig(path, dpi=150, bbox_inches="tight")
        print("saved", path)
    if "ipykernel" in sys.modules:
        plt.show()
    plt.close()


def plot_doubling(rows, title="", path=None):
    """Log-log plot of running time against n, one line per method."""
    if not rows:
        print("nothing to plot yet")
        return
    plt = _plt()
    plt.figure(figsize=(6, 4))
    for name in dict.fromkeys(r["method"] for r in rows):
        pts = [(r["n"], r["seconds"]) for r in rows if r["method"] == name]
        plt.loglog([p[0] for p in pts], [p[1] for p in pts], "o-", label=name)
    plt.xlabel("n")
    plt.ylabel("average time (s)")
    plt.title(title)
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    _finish(plt, path)

# ===========================================================================
# Project 2: Course Scheduling with Graph Coloring
# ===========================================================================
import re

EXAMPLE_TEXT = """\
# course_id, professor, [student ids]
C1, Prof_A, [s1, s2]
C2, Prof_B, [s3, s5]
C3, Prof_C, [s3, s4]
C4, Prof_D, [s1, s6]
C5, Prof_E, [s5, s6]
C6, Prof_F, [s2, s4]
"""
# conflict edges of the example: C1-C4, C1-C6, C2-C3, C3-C6, C2-C5, C4-C5 (a cycle of six courses)

_LINE = re.compile(r"^\s*([^,\[\]]+?)\s*,\s*([^,\[\]]+?)\s*,\s*\[(.*)\]\s*$")


def parse_courses(text):
    """Parse the course format. Returns courses: course_id -> (professor, [student ids]), in input order."""
    courses = {}
    for no, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        m = _LINE.match(line)
        if not m:
            raise ValueError(f"line {no}: cannot parse {raw!r}")
        courses[m.group(1)] = (m.group(2), [s.strip() for s in m.group(3).split(",") if s.strip()])
    return courses


def read_courses(path_or_text):
    """Read courses from a file path (or directly from text in the same format)."""
    if "\n" in path_or_text:
        return parse_courses(path_or_text)
    with open(path_or_text) as f:
        return parse_courses(f.read())


def write_courses(path, courses):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f:
        f.write("# course_id, professor, [student ids]\n")
        for c, (prof, students) in courses.items():
            f.write(f"{c}, {prof}, [{', '.join(students)}]\n")


def generate_courses(n, avg_degree=10, seed=0, major_size=40, courses_per_student=3):
    """Random department with n courses. Every professor teaches about two courses, and every student
    takes `courses_per_student` courses, mostly inside their own major (groups of `major_size` courses).
    The number of students is chosen so that the conflict graph has average degree about avg_degree.
    Returns courses: course_id -> (professor, [student ids])."""
    rng = random.Random(seed)
    w = max(4, len(str(n)))
    ids = [f"C{i:0{w}d}" for i in range(1, n + 1)]
    n_prof = max(1, n // 2)
    profs = [f"P{rng.randrange(n_prof):0{w}d}" for _ in range(n)]
    roster = {c: [] for c in ids}
    k = min(courses_per_student, n)
    pairs = k * (k - 1) // 2
    n_students = max(1, round(max(0.0, avg_degree - 1) * n / (2 * pairs))) if pairs else 0
    n_major = max(1, (n + major_size - 1) // major_size)
    for s in range(n_students):
        sid = f"S{s:0{w + 1}d}"
        m = rng.randrange(n_major)
        lo, hi = m * major_size, min(n, (m + 1) * major_size)
        chosen = set()
        while len(chosen) < k:
            if hi - lo >= k and rng.random() < 0.8:
                chosen.add(rng.randrange(lo, hi))
            else:
                chosen.add(rng.randrange(n))
        for i in sorted(chosen):
            roster[ids[i]].append(sid)
    return {c: (profs[i], roster[c]) for i, c in enumerate(ids)}


def write_example_files(folder="data"):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "example.txt"), "w") as f:
        f.write(EXAMPLE_TEXT)
    write_courses(os.path.join(folder, "random_40.txt"), generate_courses(40, avg_degree=6, seed=4100))


# ---------- helpers ----------------------------------------------------------

def is_valid_coloring(adj, colors):
    """True if every course has a slot and no two conflicting courses share a slot."""
    return set(colors) == set(adj) and all(colors[u] != colors[v] for u in adj for v in adj[u])


def slots_used(colors):
    return len(set(colors.values()))


def print_schedule(colors, max_courses=12):
    """Print the courses in every time slot."""
    slots = {}
    for c in sorted(colors):
        slots.setdefault(colors[c], []).append(c)
    for s in sorted(slots):
        shown = slots[s][:max_courses]
        more = f" ... (+{len(slots[s]) - max_courses})" if len(slots[s]) > max_courses else ""
        print(f"Slot {s}: {', '.join(shown)}{more}")


def draw_coloring(adj, colors=None, path=None, title="Conflict graph"):
    """Draw a small conflict graph (vertices on a circle), colored by time slot."""
    plt = _plt()
    vs = list(adj)
    pos = {v: (math.cos(2 * math.pi * i / len(vs)), math.sin(2 * math.pi * i / len(vs))) for i, v in enumerate(vs)}
    plt.figure(figsize=(5, 5))
    for u in adj:
        for v in adj[u]:
            if u < v:
                plt.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color="gray", lw=0.8, zorder=1)
    cmap = plt.get_cmap("tab10")
    for v in vs:
        col = cmap(colors[v] % 10) if colors else "white"
        plt.scatter(*pos[v], s=600, color=col, edgecolors="black", zorder=2)
        plt.text(*pos[v], v, ha="center", va="center", fontsize=8, zorder=3)
    if colors:
        title += f" ({slots_used(colors)} slots)"
    plt.title(title)
    plt.axis("off")
    _finish(plt, path)


def graph_from_edges(vertices, edges):
    adj = {v: [] for v in vertices}
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    return {v: sorted(adj[v]) for v in adj}


def _bruteforce_edges(courses):
    cs = list(courses)
    out = set()
    for i in range(len(cs)):
        pi, si = courses[cs[i]]
        for j in range(i + 1, len(cs)):
            pj, sj = courses[cs[j]]
            if pi == pj or set(si) & set(sj):
                out.add((cs[i], cs[j]))
                out.add((cs[j], cs[i]))
    return out


EXAMPLE_ADJ = {"C1": ["C4", "C6"], "C2": ["C3", "C5"], "C3": ["C2", "C6"],
               "C4": ["C1", "C5"], "C5": ["C2", "C4"], "C6": ["C1", "C3"]}
EXAMPLE_GREEDY = {"C1": 0, "C2": 0, "C3": 1, "C4": 1, "C5": 2, "C6": 2}
EXAMPLE_DSATUR_ORDER = ["C1", "C4", "C5", "C2", "C3", "C6"]
EXAMPLE_DSATUR = {"C1": 0, "C4": 1, "C5": 0, "C2": 1, "C3": 0, "C6": 1}


def _known_graphs():
    """Small graphs whose minimum number of colors is known."""
    G = []
    G.append(("example (cycle of 6)", EXAMPLE_ADJ, 2))
    G.append(("triangle", graph_from_edges("abc", [("a", "b"), ("b", "c"), ("a", "c")]), 3))
    k5 = [(a, b) for a in "abcde" for b in "abcde" if a < b]
    G.append(("complete graph K5", graph_from_edges("abcde", k5), 5))
    c7 = [(str(i), str((i + 1) % 7)) for i in range(7)]
    G.append(("cycle of 7", graph_from_edges([str(i) for i in range(7)], c7), 3))
    pet = [(f"o{i}", f"o{(i + 1) % 5}") for i in range(5)] + [(f"i{i}", f"i{(i + 2) % 5}") for i in range(5)] \
        + [(f"o{i}", f"i{i}") for i in range(5)]
    G.append(("Petersen graph", graph_from_edges([f"o{i}" for i in range(5)] + [f"i{i}" for i in range(5)], pet), 3))
    wheel = [(f"r{i}", f"r{(i + 1) % 5}") for i in range(5)] + [("hub", f"r{i}") for i in range(5)]
    G.append(("wheel with 5 spokes", graph_from_edges(["hub"] + [f"r{i}" for i in range(5)], wheel), 4))
    G.append(("4 courses, no conflicts", graph_from_edges("abcd", []), 1))
    k33 = [(a, b) for a in "abc" for b in "xyz"]
    G.append(("complete bipartite K3,3", graph_from_edges("abcxyz", k33), 2))
    gro = [(f"u{i}", f"u{(i + 1) % 5}") for i in range(5)] \
        + [(f"w{i}", f"u{(i - 1) % 5}") for i in range(5)] + [(f"w{i}", f"u{(i + 1) % 5}") for i in range(5)] \
        + [("z", f"w{i}") for i in range(5)]
    G.append(("Groetzsch graph (no triangle, needs 4)",
              graph_from_edges([f"u{i}" for i in range(5)] + [f"w{i}" for i in range(5)] + ["z"], gro), 4))
    return G


# ---------- checkers --------------------------------------------------------

def check_task1(build_conflict_graph):
    def test():
        adj = build_conflict_graph(parse_courses(EXAMPLE_TEXT))
        assert adj == EXAMPLE_ADJ, f"example: expected {EXAMPLE_ADJ}, got {adj}"
        adj = build_conflict_graph(parse_courses("X1, P1, [a]\nX2, P1, [b]\nX3, P2, [c]\n"))
        assert adj == {"X1": ["X2"], "X2": ["X1"], "X3": []}, f"same professor must be a conflict: got {adj}"
        for seed in range(20):
            courses = generate_courses(60, avg_degree=8, seed=seed)
            adj = build_conflict_graph(courses)
            assert list(adj) == list(courses), "adj must have every course as a key, in input order"
            for u in adj:
                assert adj[u] == sorted(set(adj[u])), f"neighbors of {u} must be sorted and without repeats"
                assert u not in adj[u], f"{u} conflicts with itself"
            got = {(u, v) for u in adj for v in adj[u]}
            assert got == _bruteforce_edges(courses), "wrong conflict edges on a random department"
    return check("Task 1: conflict graph with a hash table", test)


def check_task2(build_conflict_graph, greedy_coloring):
    def test():
        courses = parse_courses(EXAMPLE_TEXT)
        colors = greedy_coloring(build_conflict_graph(courses), list(courses))
        assert colors == EXAMPLE_GREEDY, f"example: expected {EXAMPLE_GREEDY}, got {colors}"
        for seed in range(20):
            courses = generate_courses(80, avg_degree=10, seed=seed)
            adj = build_conflict_graph(courses)
            for order in (list(adj), list(adj)[::-1]):
                colors = greedy_coloring(adj, order)
                assert is_valid_coloring(adj, colors), "not a valid coloring (random department)"
                done = set()
                for v in order:
                    used = {colors[u] for u in adj[v] if u in done}
                    want = min(set(range(len(used) + 1)) - used)
                    assert colors[v] == want, f"{v} should get slot {want}, the smallest slot its earlier neighbors do not use"
                    done.add(v)
    return check("Task 2: greedy coloring in input order", test)


def check_task3(build_conflict_graph, dsatur):
    def test():
        adj = build_conflict_graph(parse_courses(EXAMPLE_TEXT))
        colors, order = dsatur(adj)
        assert order == EXAMPLE_DSATUR_ORDER, f"example order: expected {EXAMPLE_DSATUR_ORDER}, got {order}"
        assert colors == EXAMPLE_DSATUR, f"example slots: expected {EXAMPLE_DSATUR}, got {colors}"
        for seed in range(15):
            adj = build_conflict_graph(generate_courses(60, avg_degree=10, seed=seed))
            colors, order = dsatur(adj)
            assert is_valid_coloring(adj, colors), "not a valid coloring (random department)"
            assert sorted(order) == sorted(adj), "order must contain every course once"
            seen = {}                                    # replay the DSatur rule step by step
            for step, v in enumerate(order):
                def key(x):
                    return (-len({seen[u] for u in adj[x] if u in seen}), -len(adj[x]), x)
                best = min((x for x in adj if x not in seen), key=key)
                assert v == best, f"step {step}: DSatur should pick {best} (most different slots, then degree, then smaller id), not {v}"
                used = {seen[u] for u in adj[v] if u in seen}
                want = min(set(range(len(used) + 1)) - used)
                assert colors[v] == want, f"{v} should get the smallest free slot {want}"
                seen[v] = colors[v]
    return check("Task 3: DSatur", test)


def check_task4(exact_min_coloring):
    def test():
        for name, adj, chi in _known_graphs():
            k, colors = exact_min_coloring(adj)
            assert k == chi, f"{name}: the minimum is {chi} slots, got {k}"
            assert is_valid_coloring(adj, colors) and slots_used(colors) <= k, f"{name}: invalid coloring {colors}"
    return check("Task 4: exact minimum by backtracking", test)
