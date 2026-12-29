import unittest
from scheduler import WAYS, average_wait, page_faults


class Tests(unittest.TestCase):
    def test_known_waits(self):                 # المثال المشهور في الكتب: 24 و3 و3
        jobs = [("A", 0, 24, 1), ("B", 0, 3, 2), ("C", 0, 3, 3)]
        self.assertEqual(average_wait(jobs, WAYS["FCFS"](jobs)), 17)
        self.assertEqual(average_wait(jobs, WAYS["SJF"](jobs)), 3)

    def test_everyone_gets_full_time(self):
        jobs = [("A", 0, 5, 1), ("B", 9, 3, 2), ("C", 2, 4, 1)]
        for way in WAYS.values():
            line = way(jobs)
            for name, arrive, need, _ in jobs:
                self.assertEqual(sum(b - a for n, a, b in line if n == name), need)
                self.assertGreaterEqual(min(a for n, a, b in line if n == name), arrive)

    def test_known_page_faults(self):           # مثال كتاب Silberschatz: 15 و12
        pages = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
        self.assertEqual((page_faults(pages, 3, "FIFO"), page_faults(pages, 3, "LRU")), (15, 12))


if __name__ == "__main__":
    unittest.main()
