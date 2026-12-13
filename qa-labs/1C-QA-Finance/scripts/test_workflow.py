import unittest
from workflow_model import Ledger

class WorkflowChecks(unittest.TestCase):
    def setUp(self):
        self.l = Ledger(10000)

    def test_day_close_and_inventory(self):
        self.l.post("PKO1", 5000)
        self.l.post("RKO1", -2000)
        self.l.post("REF1", -1000)
        self.assertEqual(self.l.balance, 12000)
        self.assertEqual(self.l.reconcile(11950), -50)

    def test_same_message_is_idempotent(self):
        self.assertTrue(self.l.post("PKO1", 5000))
        self.assertFalse(self.l.post("PKO1", 5000))
        self.assertEqual(self.l.balance, 15000)

    def test_conflicting_duplicate_is_rejected(self):
        self.l.post("PKO1", 5000)
        with self.assertRaises(ValueError):
            self.l.post("PKO1", 4000)
        self.assertEqual(self.l.balance, 15000)

    def test_reversal_preserves_history(self):
        self.l.post("PKO1", 5000)
        self.assertTrue(self.l.reverse("PKO1", "REV:PKO1"))
        self.assertFalse(self.l.reverse("PKO1", "REV:PKO1"))
        self.assertEqual((self.l.balance, len(self.l.entries)), (10000, 2))

    def test_unknown_reversal_is_atomic(self):
        with self.assertRaises(ValueError):
            self.l.reverse("MISSING", "REV:MISSING")
        self.assertEqual((self.l.balance, self.l.entries), (10000, {}))

if __name__ == "__main__":
    unittest.main(verbosity=2)
