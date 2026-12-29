import unittest
from vault import Vault, weak
GOOD = "qamar bahr shajar 7"


class Tests(unittest.TestCase):
    def setUp(self):
        self.v = Vault(); self.v.register("a", GOOD)

    def test_password_is_never_stored(self):
        self.assertNotIn(GOOD, str(self.v.users)); self.assertNotIn(GOOD.encode(), self.v.users["a"].values())

    def test_same_password_different_fingerprint(self):
        self.v.register("b", GOOD); self.assertNotEqual(self.v.users["a"]["hash"], self.v.users["b"]["hash"])

    def test_locks_after_five(self):
        for _ in range(5): self.v.login("a", "x")
        self.assertEqual(self.v.login("a", GOOD), "الحساب مقفل")

    def test_message_does_not_reveal_name(self):
        self.assertEqual(self.v.login("a", "x"), self.v.login("nobody", "x"))

    def test_weak_refused(self):
        for p in ("password", "short", "aaaaaaaaaaaaaa"):
            self.assertTrue(weak(p)); self.assertRaises(ValueError, self.v.register, p, p)


if __name__ == "__main__":
    unittest.main()
