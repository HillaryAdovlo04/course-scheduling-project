import unittest

from starter import (
    build_conflict_graph,
    greedy_coloring,
    dsatur,
    exact_min_coloring
)


class TestCourseScheduling(unittest.TestCase):

    # Test 1: No courses
    def test_empty_graph(self):
        adj = {}

        self.assertEqual(build_conflict_graph({}), {})
        self.assertEqual(greedy_coloring(adj, []), {})
        self.assertEqual(dsatur(adj), ({}, []))
        self.assertEqual(exact_min_coloring(adj), (0, {}))

    # Test 2: Courses with no conflicts
    def test_no_conflicts(self):
        adj = {
            "C1": [],
            "C2": [],
            "C3": []
        }

        greedy = greedy_coloring(adj, list(adj))
        dsatur_colors, order = dsatur(adj)
        minimum, colors = exact_min_coloring(adj)

        self.assertEqual(len(set(greedy.values())), 1)
        self.assertEqual(len(set(dsatur_colors.values())), 1)
        self.assertEqual(minimum, 1)

    # Test 3: Three courses that all conflict
    def test_triangle_graph(self):
        adj = {
            "C1": ["C2", "C3"],
            "C2": ["C1", "C3"],
            "C3": ["C1", "C2"]
        }

        greedy = greedy_coloring(adj, list(adj))
        dsatur_colors, order = dsatur(adj)
        minimum, colors = exact_min_coloring(adj)

        self.assertEqual(len(set(greedy.values())), 3)
        self.assertEqual(len(set(dsatur_colors.values())), 3)
        self.assertEqual(minimum, 3)

    # Test 4: Courses sharing a professor
    def test_shared_professor(self):
        courses = {
            "C1": ("Prof_A", ["S1"]),
            "C2": ("Prof_A", ["S2"])
        }

        expected = {
            "C1": ["C2"],
            "C2": ["C1"]
        }

        self.assertEqual(
            build_conflict_graph(courses), expected
        )

    # Test 5: Courses sharing multiple students
    def test_duplicate_conflicts(self):
        courses = {
            "C1": ("Prof_A", ["S1", "S2"]),
            "C2": ("Prof_B", ["S1", "S2"])
        }

        expected = {
            "C1": ["C2"],
            "C2": ["C1"]
        }

        self.assertEqual(
            build_conflict_graph(courses), expected
        )


if __name__ == "__main__":
    unittest.main()
