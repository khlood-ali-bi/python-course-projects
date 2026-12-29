import itertools
import unittest
from delivery import Delivery, Graph, HashTable, ROADS


class Tests(unittest.TestCase):
    def test_queue_first_in_first_out(self):
        d = Delivery(); d.add("770000001", "أ", "حدة"); d.add("770000002", "ب", "مذبح")
        self.assertEqual(d.deliver()[0], "770000001")

    def test_undo_returns_last(self):
        d = Delivery(); d.add("770000001", "أ", "حدة"); d.deliver(); d.cancel_last()
        self.assertEqual(d.orders[0], ("770000001", "حدة"))

    def test_hash_collision_and_update(self):
        t = HashTable(1); t.put("1", "أ"); t.put("2", "ب"); t.put("1", "ج")
        self.assertEqual((t.get("1"), t.get("2"), t.get("3")), ("ج", "ب", None))

    def test_shortest_equals_trying_every_path(self):
        g = Graph(ROADS); places = list(g.near)
        def every(a, b, seen):
            return 0 if a == b else min([w + every(n, b, seen | {n}) for n, w in g.near[a].items() if n not in seen] or [10**6])
        for a, b in itertools.permutations(places, 2):
            self.assertEqual(g.shortest(a, b)[0], every(a, b, {a}))


if __name__ == "__main__":
    unittest.main()
