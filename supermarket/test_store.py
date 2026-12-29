import unittest
from store import Store, StoreError


class TestStore(unittest.TestCase):
    def setUp(self):
        self.s = Store(":memory:")

    def test_sell(self):
        self.assertEqual(self.s.sell({"1001": 2, "1002": 1}, "٢٥٠٠٠"), (1, 4800))
        self.assertEqual(self.s.get("1001")["qty"], 18)
        self.assertEqual(self.s.report()[:2], (1, 20200))

    def test_paid_less(self):
        with self.assertRaises(StoreError):
            self.s.sell({"1001": 1}, "9000")

    def test_not_enough_rolls_back(self):
        with self.assertRaises(StoreError):
            self.s.sell({"1001": 1, "1010": 9}, "99999")
        self.assertEqual(self.s.get("1001")["qty"], 20)      # رجع كل شيء كما كان
        self.assertEqual(self.s.report()[0], 0)

    def test_empty_and_unknown(self):
        for cart in ({}, {"x": 1}):
            with self.assertRaises(StoreError):
                self.s.sell(cart, "100")

    def test_products(self):
        self.s.save_product("2001", "عسل", "٨٠٠٠", 5, 2)
        self.s.save_product("2001", "عسل سدر", 9000, 1, 2)
        self.assertEqual(self.s.get("2001")["price"], 9000)
        self.assertIn("عسل سدر", [p["name"] for p in self.s.low_stock()])
        for bad in ("-5", "abc", "0", "", "1.5"):
            with self.assertRaises(StoreError):
                self.s.save_product("1", "س", bad, 1, 1)

    def test_old_invoice_keeps_price(self):
        self.s.sell({"1002": 1}, 1200)
        self.s.save_product("1002", "سكر 1 كيلو", 1500, 10, 5)
        self.assertIn("1,200", self.s.receipt(1))


if __name__ == "__main__":
    unittest.main()
