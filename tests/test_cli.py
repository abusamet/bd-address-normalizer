# SPDX-License-Identifier: MIT
import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout

from bd_address_normalizer.cli import main

GOOD = ("Flat 4B, House 12, Road 5, Sector 10, Uttara, Dhaka 1230, "
        "near Uttara High School, phone 01712345678")


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class TestCli(unittest.TestCase):
    def test_check(self):
        code, out, _ = run(["check", GOOD])
        self.assertEqual(code, 0)
        self.assertIn("courier_ready", out)

    def test_check_json(self):
        code, out, _ = run(["check", "--json", GOOD])
        data = json.loads(out)
        self.assertEqual(data["district"], "Dhaka")
        self.assertEqual(data["grade"], "courier_ready")

    def test_strict_fails_unready(self):
        code, _, _ = run(["check", "--strict", "Mirpur, Dhaka"])
        self.assertEqual(code, 1)

    def test_districts(self):
        code, out, _ = run(["districts"])
        self.assertEqual(code, 0)
        self.assertIn("Total: 64 districts", out)

    def test_demo(self):
        code, out, _ = run(["demo"])
        self.assertEqual(code, 0)
        self.assertIn("INPUT:", out)


if __name__ == "__main__":
    unittest.main()
