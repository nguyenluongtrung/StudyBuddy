"""Thống kê pull request của sprint từ GitHub."""
import argparse
import json
import statistics
import subprocess
import sys
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

TZ = timezone(timedelta(hours=7))
NO_REVIEW_MARK = 'merge không review'


def fetch_prs():
    cmd = ['gh', 'pr', 'list', '--state', 'all', '--limit', '500', '--json',
           'number,title,author,createdAt,mergedAt,closedAt,state,reviews,comments']
    out = subprocess.run(cmd, check=True, capture_output=True, text=True, encoding='utf-8')
    return json.loads(out.stdout)


def parse_time(iso):
    if not iso:
        return None
    return datetime.fromisoformat(iso.replace('Z', '+00:00'))


def login_of(person):
    return (person or {}).get('login', '')


def compute(prs, start, end, tz=TZ):
    rows = []
    merged = open_count = closed_unmerged = 0
    reviewed = flagged = 0
    lead_times = []
    authors = Counter()

    for pr in prs:
        created = parse_time(pr['createdAt'])
        if not start <= created.astimezone(tz).date() <= end:
            continue

        author = login_of(pr.get('author'))
        state = pr.get('state', '')
        has_review = any(login_of(r.get('author')) != author
                         for r in pr.get('reviews') or [])
        has_mark = any(NO_REVIEW_MARK in (c.get('body') or '').strip().lower()
                       for c in pr.get('comments') or [])

        lead = None
        merged_at = parse_time(pr.get('mergedAt'))
        if merged_at:
            lead = round((merged_at - created).total_seconds() / 3600, 1)
            lead_times.append((merged_at - created).total_seconds() / 3600)

        if state == 'MERGED':
            merged += 1
        elif state == 'OPEN':
            open_count += 1
        elif state == 'CLOSED':
            closed_unmerged += 1
        reviewed += has_review
        flagged += has_mark
        authors[author] += 1
        rows.append({'number': pr['number'], 'author': author, 'state': state,
                     'reviewed': has_review, 'lead_time_hours': lead})

    return {
        'total': len(rows),
        'merged': merged,
        'open': open_count,
        'closed_unmerged': closed_unmerged,
        'reviewed': reviewed,
        'merged_without_review_comment': flagged,
        'lead_time_avg_hours': round(statistics.mean(lead_times), 1) if lead_times else None,
        'lead_time_median_hours': round(statistics.median(lead_times), 1) if lead_times else None,
        'by_author': sorted(authors.items(), key=lambda kv: (-kv[1], kv[0])),
        'prs': sorted(rows, key=lambda r: r['number']),
    }


def fmt_hours(value):
    return '—' if value is None else str(value)


def render_markdown(result, start, end, generated_on):
    total = result['total']
    percent = int(100 * result['reviewed'] / total + 0.5) if total else 0
    lines = [
        '# Số liệu PR',
        '',
        f'Sinh tự động bằng `python scripts/pr_stats.py` ngày {generated_on:%d/%m/%Y}, '
        f'tính các PR mở từ {start:%d/%m} đến {end:%d/%m/%Y}. Không sửa tay file này.',
        '',
        '| Chỉ số | Giá trị |',
        '|---|---|',
        f'| Tổng số PR | {total} |',
        f'| Đã merge | {result["merged"]} |',
        f'| Còn mở | {result["open"]} |',
        f'| Đóng không merge | {result["closed_unmerged"]} |',
        f'| PR có review của người khác | {result["reviewed"]} ({percent}%) |',
        f'| PR có comment "merge không review" | {result["merged_without_review_comment"]} |',
        f'| Thời gian mở → merge, trung bình (giờ) | {fmt_hours(result["lead_time_avg_hours"])} |',
        f'| Thời gian mở → merge, trung vị (giờ) | {fmt_hours(result["lead_time_median_hours"])} |',
        '',
        '## Theo người',
        '',
        '| Tác giả | Số PR |',
        '|---|---|',
    ]
    lines += [f'| {login} | {count} |' for login, count in result['by_author']]
    lines += [
        '',
        '## Từng PR',
        '',
        '| PR | Tác giả | Trạng thái | Có review | Mở → merge (giờ) |',
        '|---|---|---|---|---|',
    ]
    lines += [f'| #{r["number"]} | {r["author"]} | {r["state"]} | '
              f'{"có" if r["reviewed"] else "không"} | {fmt_hours(r["lead_time_hours"])} |'
              for r in result['prs']]
    lines.append('')
    return '\n'.join(lines)


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    now = datetime.now(TZ).date()
    parser = argparse.ArgumentParser(description='Sinh số liệu PR của sprint từ GitHub.')
    parser.add_argument('--start', type=date.fromisoformat, default=date(2026, 12, 7))
    parser.add_argument('--end', type=date.fromisoformat, default=date(2026, 12, 12))
    parser.add_argument('--today', type=date.fromisoformat, default=now)
    parser.add_argument('--output', default='docs/metrics/pr-stats.md')
    args = parser.parse_args()

    result = compute(fetch_prs(), args.start, args.end)
    text = render_markdown(result, args.start, args.end, args.today)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding='utf-8', newline='\n')
    print(f'Đã ghi {out}, tổng {result["total"]} PR')


if __name__ == '__main__':
    main()
