"""Runs the 10 tests from test_plan.md with a fake clock.  Run: python test_login.py"""
import os
import unittest

import login_system as ls

TEST_LOG = "test_login_attempts.log"
GOOD = "Practice-Only-Pass-1"


class LoginTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if os.path.exists(TEST_LOG):
            os.remove(TEST_LOG)
        ls.LOG_FILE = TEST_LOG
        ls.ITERATIONS = 20_000        # faster tests; logic is identical

    def setUp(self):
        ls.users.clear()
        self.t = [1000.0]
        ls.now = lambda: self.t[0]
        ls.add_user("demo", GOOD)
        ls.add_user("alice", "Another-Practice-Pass-2")

    def test_01_correct_password(self):
        self.assertTrue(ls.login("demo", GOOD).startswith("Welcome"))
        self.assertEqual(ls.users["demo"]["failed"], 0)

    def test_02_two_wrong_not_locked(self):
        self.assertEqual(ls.login("demo", "x"), ls.SAME_MESSAGE)
        self.assertEqual(ls.login("demo", "y"), ls.SAME_MESSAGE)
        self.assertEqual(ls.users["demo"]["locked_until"], 0.0)

    def test_03_success_resets_counter(self):
        ls.login("demo", "x"); ls.login("demo", "y")
        self.assertTrue(ls.login("demo", GOOD).startswith("Welcome"))
        self.assertEqual(ls.users["demo"]["failed"], 0)

    def test_04_three_wrong_locks(self):
        ls.login("demo", "x"); ls.login("demo", "y")
        msg = ls.login("demo", "z")
        self.assertIn("locked for 5 minutes", msg)

    def test_05_refused_during_lock(self):
        for p in "xyz":
            ls.login("demo", p)
        self.t[0] += 60
        msg = ls.login("demo", GOOD)
        self.assertIn("locked", msg)
        self.assertIn("4 min", msg)     # 240 s left

    def test_06_works_after_lock(self):
        for p in "xyz":
            ls.login("demo", p)
        self.t[0] += 5 * 60 + 1
        self.assertTrue(ls.login("demo", GOOD).startswith("Welcome"))

    def test_06b_lock_does_not_end_early(self):
        for p in "xyz":
            ls.login("demo", p)
        self.t[0] += 5 * 60 - 1
        self.assertIn("locked", ls.login("demo", GOOD))

    def test_07_same_message_unknown_user(self):
        self.assertEqual(ls.login("nobody", "whatever"), ls.login("demo", "wrong"))

    def test_08_no_plain_passwords_stored(self):
        for rec in ls.users.values():
            for value in rec.values():
                self.assertNotEqual(value, GOOD)
                self.assertNotEqual(value, GOOD.encode())
            self.assertIsInstance(rec["salt"], bytes)
            self.assertNotEqual(rec["hash"], GOOD.encode())
        self.assertNotEqual(ls.users["demo"]["salt"], ls.users["alice"]["salt"])

    def test_09_log_format(self):
        ls.login("demo", "x")
        ls.login("hunter2-typed-in-username-box", "x")
        ls.login("demo", GOOD)
        with open(TEST_LOG, encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn(GOOD, text)
        self.assertNotIn("hunter2", text)
        self.assertIn("username=unknown-user result=FAILURE", text)
        self.assertIn("username=demo result=SUCCESS", text)

    def test_10_other_user_unaffected(self):
        for p in "xyz":
            ls.login("demo", p)
        self.assertTrue(ls.login("alice", "Another-Practice-Pass-2").startswith("Welcome"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
