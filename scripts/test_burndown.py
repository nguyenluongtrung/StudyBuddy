import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import burndown  # noqa: E402


def issue(number, label, created, closed=None):
    return {'number': number, 'title': f'issue {number}',
            'labels': [{'name': label}] if label else [],
            'createdAt': created, 'closedAt': closed}


ISSUES = [
    issue(1, 'sp:2', '2026-12-07T10:00:00Z', '2026-12-08T05:00:00Z'),
    issue(2, 'sp:3', '2026-12-08T01:00:00Z', '2026-12-09T20:00:00Z'),
    issue(3, 'sp:1', '2026-12-09T02:00:00Z'),
    issue(4, None, '2026-12-09T03:00:00Z'),
]
START, END, TODAY = date(2026, 12, 8), date(2026, 12, 12), date(2026, 12, 10)


class ParsePointsTest(unittest.TestCase):
    def test_sp_label(self):
        self.assertEqual(burndown.parse_points([{'name': 'bug'}, {'name': 'sp:3'}]), 3)

    def test_no_sp_label(self):
        self.assertIsNone(burndown.parse_points([{'name': 'bug'}]))


class ComputeTest(unittest.TestCase):
    def setUp(self):
        self.result = burndown.compute(ISSUES, START, END, TODAY)

    def test_days(self):
        rows = [(d['date'].day, d['committed'], d['done'], d['remaining'], d['ideal'])
                for d in self.result['days']]
        self.assertEqual(rows, [(8, 5, 2, 3, 6.0), (9, 6, 2, 4, 4.5), (10, 6, 5, 1, 3.0)])

    def test_summary(self):
        self.assertEqual(self.result['total_committed'], 6)
        self.assertEqual(self.result['velocity'], 5)
        self.assertEqual(self.result['closed_count'], 2)
        self.assertEqual(self.result['open_count'], 1)
        self.assertEqual(self.result['unpointed'], [4])


class RenderTest(unittest.TestCase):
    def test_markdown(self):
        result = burndown.compute(ISSUES, START, END, TODAY)
        text = burndown.render_markdown(result, 'Sprint 6', TODAY)
        self.assertIn('| Ngày | Đã cam kết | Đã xong | Còn lại | Lý tưởng |', text)
        self.assertIn('xychart-beta', text)
        self.assertIn('10/12', text)


if __name__ == '__main__':
    unittest.main()
