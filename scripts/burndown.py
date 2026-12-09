"""Tạo biểu đồ burndown cho một sprint từ các issue GitHub."""
import argparse
import json
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

TZ = timezone(timedelta(hours=7))


def fetch_issues(milestone):
    cmd = ['gh', 'issue', 'list', '--milestone', milestone, '--state', 'all',
           '--limit', '500', '--json', 'number,title,labels,createdAt,closedAt']
    out = subprocess.run(cmd, check=True, capture_output=True, text=True, encoding='utf-8')
    return json.loads(out.stdout)


def parse_points(labels):
    for label in labels:
        name = label.get('name', '')
        if name.startswith('sp:') and name[3:].isdigit():
            return int(name[3:])
    return None


def local_date(iso, tz):
    if not iso:
        return None
    return datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(tz).date()


def compute(issues, start, end, today, tz=TZ):
    pointed, unpointed = [], []
    for issue in issues:
        points = parse_points(issue.get('labels', []))
        if points is None:
            unpointed.append(issue['number'])
            continue
        pointed.append((points, local_date(issue['createdAt'], tz),
                        local_date(issue.get('closedAt'), tz)))

    last = min(end, today)
    n = (end - start).days + 1
    days = []
    for i in range((last - start).days + 1):
        d = start + timedelta(days=i)
        committed = sum(p for p, c, _ in pointed if c <= d)
        done = sum(p for p, _, x in pointed if x and x <= d)
        days.append({'date': d, 'committed': committed, 'done': done,
                     'remaining': committed - done, 'ideal': 0})

    total = days[-1]['committed'] if days else 0
    for i, row in enumerate(days):
        row['ideal'] = 0 if n == 1 else round(total * (1 - i / (n - 1)), 1)

    return {
        'days': days,
        'total_committed': total,
        'velocity': sum(p for p, _, x in pointed if x and x <= end),
        'closed_count': sum(1 for _, _, x in pointed if x),
        'open_count': sum(1 for _, _, x in pointed if not x),
        'unpointed': sorted(unpointed),
    }


def render_markdown(result, milestone, generated_on):
    days = result['days']
    unpointed = ', '.join(f'#{n}' for n in result['unpointed']) or 'không có'
    labels = ', '.join(f'"{d["date"]:%d/%m}"' for d in days)
    ideal = ', '.join(str(d['ideal']) for d in days)
    remaining = ', '.join(str(d['remaining']) for d in days)
    lines = [
        f'# Burndown {milestone}',
        '',
        f'Sinh tự động bằng `python scripts/burndown.py` ngày {generated_on:%d/%m/%Y}. Không sửa tay file này.',
        '',
        f'- Tổng điểm đã cam kết: {result["total_committed"]}',
        f'- Velocity (điểm đã xong): {result["velocity"]}',
        f'- Issue đã đóng / còn mở: {result["closed_count"]} / {result["open_count"]}',
        f'- Issue chưa có story point: {unpointed}',
        '',
        '| Ngày | Đã cam kết | Đã xong | Còn lại | Lý tưởng |',
        '|---|---|---|---|---|',
    ]
    lines += [f'| {d["date"]:%d/%m} | {d["committed"]} | {d["done"]} | {d["remaining"]} | {d["ideal"]} |'
              for d in days]
    lines += [
        '',
        '```mermaid',
        'xychart-beta',
        f'    title "Burndown {milestone}"',
        f'    x-axis [{labels}]',
        f'    y-axis "Story point" 0 --> {max(result["total_committed"], 1)}',
        f'    line [{ideal}]',
        f'    line [{remaining}]',
        '```',
        '',
        'Đường thứ nhất là lý tưởng, đường thứ hai là điểm còn lại thực tế.',
        '',
    ]
    return '\n'.join(lines)


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    now = datetime.now(TZ).date()
    parser = argparse.ArgumentParser(description='Sinh burndown của sprint từ issue GitHub.')
    parser.add_argument('--milestone', default='Sprint 6')
    parser.add_argument('--start', type=date.fromisoformat, default=date(2026, 12, 8))
    parser.add_argument('--end', type=date.fromisoformat, default=date(2026, 12, 12))
    parser.add_argument('--today', type=date.fromisoformat, default=now)
    parser.add_argument('--output', default='docs/metrics/burndown.md')
    args = parser.parse_args()

    result = compute(fetch_issues(args.milestone), args.start, args.end, args.today)
    text = render_markdown(result, args.milestone, args.today)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding='utf-8', newline='\n')
    print(f'Đã ghi {out}, velocity {result["velocity"]}')


if __name__ == '__main__':
    main()
