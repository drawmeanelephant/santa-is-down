import unittest

from north_pole.routing import plan_route


class RoutingTests(unittest.TestCase):
    def test_nearest_neighbor_and_alphabetical_ties(self):
        distances = {("Depot", "B"): 2, ("Depot", "A"): 2, ("A", "B"): 1}
        self.assertEqual(plan_route("Depot", ["B", "A", "A"], distances), ["Depot", "A", "B"])

    def test_no_destinations(self):
        self.assertEqual(plan_route("Depot", ["Depot"], {}), ["Depot"])

    def test_missing_distance_is_reported(self):
        with self.assertRaises(KeyError):
            plan_route("Depot", ["A"], {})

    def test_colocated_stop_is_visited_first(self):
        distances = {("Depot", "A"): 0, ("Depot", "B"): 3, ("A", "B"): 3, ("B", "A"): 3}
        self.assertEqual(plan_route("Depot", ["A", "B"], distances), ["Depot", "A", "B"])
