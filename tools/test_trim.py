import unittest

import trim


class TrimTest(unittest.TestCase):

    def test_color_codes_removed(self):
        self.assertEqual(trim.failures_only("\x1b[31merror: broken\x1b[0m"), "error: broken")

    def test_failing_line_with_after_and_before_dropped(self):
        text = "ok one\nTest failed here\nsecond line\nok two"
        result = trim.failures_only(text)
        self.assertEqual(result, "Test failed here\nsecond line")

    def test_nothing_to_report_keeps_last_15_lines(self):
        text = "\n".join(f"line {i}" for i in range(1, 21))
        result = trim.failures_only(text)
        self.assertEqual(result, "\n".join(f"line {i}" for i in range(6, 21)))

    def test_limit_cuts_result(self):
        text = "error " + "x" * 50
        result = trim.failures_only(text, limit=10)
        self.assertEqual(len(result), 10)