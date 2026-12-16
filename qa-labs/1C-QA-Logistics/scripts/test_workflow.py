import unittest
from workflow_model import Planner

class WorkflowChecks(unittest.TestCase):
    def setUp(self):
        self.p = Planner(100, {"A": 20, "B": 10})

    def test_replanning_and_actual(self):
        self.p.approve("T1", "A", 420, 480, 20)
        self.p.approve("T2", "B", 420, 480, 10)
        self.assertEqual(self.p.free, 70)
        self.p.cancel("T1")
        self.p.approve("T1", "A", 480, 540, 15)
        self.p.complete("T1", 12)
        self.assertEqual((self.p.stock, self.p.free), (88, 78))

    def test_overlap_rejected(self):
        self.p.approve("T1", "A", 420, 480, 20)
        with self.assertRaises(ValueError):
            self.p.approve("T2", "A", 450, 510, 5)
        self.assertEqual(self.p.free, 80)

    def test_adjacent_intervals_allowed(self):
        self.p.approve("T1", "A", 420, 480, 20)
        self.p.approve("T2", "A", 480, 540, 10)
        self.assertEqual(self.p.free, 70)

    def test_repeat_completion_rejected(self):
        self.p.approve("T1", "A", 420, 480, 20)
        self.p.complete("T1", 19)
        with self.assertRaises(ValueError):
            self.p.complete("T1", 19)
        self.assertEqual(self.p.stock, 81)

    def test_invalid_capacity_no_reserve(self):
        with self.assertRaises(ValueError):
            self.p.approve("T1", "B", 420, 480, 11)
        self.assertEqual((self.p.free, self.p.trips), (100, {}))

if __name__ == "__main__":
    unittest.main(verbosity=2)
