import time
import unittest

import workspace


class FormatAgeTest(unittest.TestCase):

    def test_95_seconds_returns_1m(self):
        mtime = time.time() - 95
        self.assertEqual(workspace.format_age(mtime), "1m")

    def test_7300_seconds_returns_2h(self):
        mtime = time.time() - 7300
        self.assertEqual(workspace.format_age(mtime), "2h")

    def test_180000_seconds_returns_2d(self):
        mtime = time.time() - 180000
        self.assertEqual(workspace.format_age(mtime), "2d")

    def test_future_time_returns_0s(self):
        mtime = time.time() + 100
        self.assertEqual(workspace.format_age(mtime), "0s")
