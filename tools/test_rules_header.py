"""Tests for the header on top of every text of the library."""
import unittest

if __package__:
    from .rules_header import read_header
else:
    from rules_header import read_header


class HeaderTests(unittest.TestCase):
    def test_reads_the_keys_and_returns_the_rest(self):
        header, body = read_header("---\nedition: 11\nsource: a tea book: second print\n---\n# Tea\n\nBoil.\n")
        self.assertEqual({"edition": "11", "source": "a tea book: second print"}, header)
        self.assertEqual("# Tea\n\nBoil.\n", body)

    def test_names_are_lower_case_and_trimmed(self):
        self.assertEqual({"edition": "11"}, read_header("---\n Edition :  11 \n---\nTea\n")[0])

    def test_a_text_without_header_stays_as_it_is(self):
        for text in ("", "# Tea\n", "Tea\n---\nedition: 11\n---\n", "---\nedition: 11\nno end\n"):
            with self.subTest(text=text):
                self.assertEqual(({}, text), read_header(text))

    def test_skips_empty_lines_and_lines_without_a_colon(self):
        self.assertEqual({"edition": "11"}, read_header("---\n\nnothing here\nedition: 11\n---\n")[0])

    def test_reads_windows_line_ends(self):
        self.assertEqual(({"edition": "11"}, "Tea\r\n"), read_header("---\r\nedition: 11\r\n---\r\nTea\r\n"))


if __name__ == "__main__":
    unittest.main()
