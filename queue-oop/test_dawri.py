import unittest
from dawri_oop import *

class T(unittest.TestCase):
    def setUp(self):
        self.h = Hospital(); self.h.add_department(UrgentDepartment("الدكتور", "الدور الأول", 10)); self.h.senders = []
    def test_order_and_numbers(self):
        a = self.h.register("أ", "770000001", "الدكتور"); b = self.h.register("ب", "770000002", "الدكتور")
        self.assertEqual((a.number, b.number), (1, 2)); self.assertIs(self.h.call("الدكتور"), a)
    def test_urgent_first(self):
        self.h.register("أ", "770000001", "الدكتور"); u = self.h.register("ط", "770000002", "الدكتور", urgent=True)
        self.assertIs(self.h.call("الدكتور"), u)
    def test_bad_input_takes_no_number(self):
        for n, p in [("", "770000001"), ("أ", "123"), ("أ", "870000001")]:
            with self.assertRaises(ValueError): self.h.register(n, p, "الدكتور")
        self.assertEqual(self.h.register("أ", "770000001", "الدكتور").number, 1)
    def test_phone_hidden(self):
        with self.assertRaises(AttributeError): self.h.register("أ", "770000001", "الدكتور").__phone
    def test_empty_and_abstract(self):
        self.assertIsNone(self.h.call("الدكتور"))
        with self.assertRaises(TypeError): Sender()

if __name__ == "__main__": unittest.main()
