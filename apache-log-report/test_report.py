import unittest
from pathlib import Path
from report import report, summarize


def row(code):
    return f'192.0.2.1 - - [05/Mar/2026:08:10:00 +0000] "GET / HTTP/1.1" {code} -'


class ReportTests(unittest.TestCase):
    def test_example(self):
        rows = Path(__file__).with_name("sample.txt").read_text().splitlines()
        text, result = report(rows, 20)
        self.assertEqual(result, 0)
        self.assertIn("16.67% (2/12)", text)
        self.assertIn("Skipped rows: 1", text)
        self.assertNotIn("192.0.2.", text)

    def test_exact_limit_passes(self):
        self.assertEqual(report([row(200), row(500)], 50)[1], 0)

    def test_over_limit_fails(self):
        self.assertEqual(report([row(503), "broken", row(200)], 49)[1], 1)

    def test_client_errors_are_separate(self):
        self.assertEqual(report([row(404), row(400)], 0)[1], 0)

    def test_no_valid_records(self):
        for lines in [[], ["bad row", row(777)]]:
            self.assertEqual(report(lines, 10)[1], 2)

    def test_combined_log(self):
        counts, skipped = summarize([row(302) + ' "-" "demo browser"'])
        self.assertEqual((counts, skipped), ({302: 1}, 0))


if __name__ == "__main__":
    unittest.main()
