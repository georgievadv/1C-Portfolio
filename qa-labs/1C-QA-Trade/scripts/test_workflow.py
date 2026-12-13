import unittest
from workflow_model import Warehouse

class WorkflowChecks(unittest.TestCase):
    def setUp(self):
        self.w = Warehouse(100)

    def test_partial_shipment_cancel_return(self):
        self.w.reserve("A", 80)
        self.w.reserve("B", 20)
        self.w.ship("A", 30)
        self.assertEqual((self.w.stock, self.w.free), (70, 0))
        self.w.cancel("A")
        self.assertEqual(self.w.free, 50)
        self.w.return_goods("A", 5)
        self.assertEqual((self.w.stock, self.w.free), (75, 55))

    def test_deficit_does_not_change_stock(self):
        self.w.reserve("A", 80)
        with self.assertRaises(ValueError):
            self.w.reserve("B", 40)
        self.assertEqual((self.w.stock, self.w.free, self.w.orders), (100, 20, {"A": 80}))

    def test_repeated_order_rejected(self):
        self.w.reserve("A", 40)
        with self.assertRaises(ValueError):
            self.w.reserve("A", 40)
        self.assertEqual(self.w.free, 60)

    def test_over_return_rejected(self):
        self.w.reserve("A", 10)
        self.w.ship("A", 10)
        self.w.return_goods("A", 8)
        with self.assertRaises(ValueError):
            self.w.return_goods("A", 3)
        self.assertEqual(self.w.stock, 98)

    def test_over_shipment_is_atomic(self):
        self.w.reserve("A", 20)
        with self.assertRaises(ValueError):
            self.w.ship("A", 21)
        self.assertEqual((self.w.stock, self.w.free, self.w.orders["A"]), (100, 80, 20))

if __name__ == "__main__":
    unittest.main(verbosity=2)
