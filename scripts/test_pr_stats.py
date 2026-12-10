import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pr_stats  # noqa: E402


def pr(number, author, state, created, merged=None, closed=None, reviews=(), comments=()):
    return {
        'number': number, 'title': f'pr {number}', 'author': {'login': author},
        'createdAt': created, 'mergedAt': merged, 'closedAt': closed, 'state': state,
        'reviews': [{'author': {'login': login}, 'state': 'APPROVED'} for login in reviews],
        'comments': [{'author': {'login': author}, 'body': body} for body in comments],
    }


PRS = [
    pr(1, 'dave', 'MERGED', '2026-12-05T03:00:00Z', '2026-12-05T05:00:00Z', reviews=['bob']),
    pr(2, 'alice', 'MERGED', '2026-12-08T01:00:00Z', '2026-12-08T03:00:00Z', reviews=['bob']),
    pr(3, 'bob', 'MERGED', '2026-12-08T04:00:00Z', '2026-12-08T08:00:00Z',
       reviews=['bob'], comments=['  Merge không review  ']),
    pr(4, 'alice', 'OPEN', '2026-12-09T02:00:00Z'),
    pr(5, 'carol', 'CLOSED', '2026-12-09T03:00:00Z', closed='2026-12-09T06:00:00Z'),
]
START, END, TODAY = date(2026, 12, 7), date(2026, 12, 12), date(2026, 12, 10)


class ComputeTest(unittest.TestCase):
    def setUp(self):
        self.result = pr_stats.compute(PRS, START, END)

    def test_result(self):
        self.assertEqual(self.result, {
            'total': 4,
            'merged': 2,
            'open': 1,
            'closed_unmerged': 1,
            'reviewed': 1,
            'merged_without_review_comment': 1,
            'lead_time_avg_hours': 3.0,
            'lead_time_median_hours': 3.0,
            'by_author': [('alice', 2), ('bob', 1), ('carol', 1)],
            'prs': [
                {'number': 2, 'author': 'alice', 'state': 'MERGED',
                 'reviewed': True, 'lead_time_hours': 2.0},
                {'number': 3, 'author': 'bob', 'state': 'MERGED',
                 'reviewed': False, 'lead_time_hours': 4.0},
                {'number': 4, 'author': 'alice', 'state': 'OPEN',
                 'reviewed': False, 'lead_time_hours': None},
                {'number': 5, 'author': 'carol', 'state': 'CLOSED',
                 'reviewed': False, 'lead_time_hours': None},
            ],
        })

    def test_no_merged(self):
        result = pr_stats.compute([PRS[3]], START, END)
        self.assertIsNone(result['lead_time_avg_hours'])
        self.assertIsNone(result['lead_time_median_hours'])

    def test_timezone_boundary(self):
        edge = [pr(9, 'alice', 'OPEN', '2026-12-06T18:00:00Z')]
        self.assertEqual(pr_stats.compute(edge, START, END)['total'], 1)
        self.assertEqual(pr_stats.compute(edge, date(2026, 12, 8), END)['total'], 0)
        self.assertEqual(pr_stats.compute(edge, START, date(2026, 12, 6))['total'], 0)


class RenderTest(unittest.TestCase):
    def test_markdown(self):
        result = pr_stats.compute(PRS, START, END)
        text = pr_stats.render_markdown(result, START, END, TODAY)
        self.assertIn('# Số liệu PR', text)
        self.assertIn('ngày 10/12/2026, tính các PR mở từ 07/12 đến 12/12/2026', text)
        self.assertIn('| Tổng số PR | 4 |', text)
        self.assertIn('| PR có review của người khác | 1 (25%) |', text)
        self.assertIn('## Từng PR', text)
        self.assertIn('#2', text)
        self.assertIn('—', text)

    def test_empty(self):
        result = pr_stats.compute([], START, END)
        text = pr_stats.render_markdown(result, START, END, TODAY)
        self.assertIn('| PR có review của người khác | 0 (0%) |', text)
        self.assertIn('| Thời gian mở → merge, trung bình (giờ) | — |', text)


if __name__ == '__main__':
    unittest.main()
