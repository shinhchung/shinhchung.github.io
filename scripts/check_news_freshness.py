#!/usr/bin/env python3
"""Check that every due daily edition in the last week is publicly indexed."""
import argparse
import sys
from datetime import datetime, time, timedelta
from html.parser import HTMLParser
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo


class NewsIndex(HTMLParser):
    def __init__(self):
        super().__init__()
        self.kind = None
        self.editions = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'li':
            self.kind = attrs.get('data-kind')
        if tag == 'time' and self.kind in ('morning', 'evening'):
            self.editions.add((attrs.get('datetime'), self.kind))

    def handle_endtag(self, tag):
        if tag == 'li':
            self.kind = None


def expected_editions(now):
    due = set()
    for offset in range(7):
        day = now.date() - timedelta(days=offset)
        for kind, hour, minute in [('morning', 5, 0), ('evening', 20, 30)]:
            deadline = datetime.combine(day, time(hour, minute), now.tzinfo) + timedelta(minutes=90)
            if now >= deadline:
                due.add((day.isoformat(), kind))
    return due


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--now', help='Timezone-aware ISO timestamp for a diagnostic replay')
    args = parser.parse_args()
    now = datetime.fromisoformat(args.now) if args.now else datetime.now(ZoneInfo('America/New_York'))
    if now.tzinfo is None:
        parser.error('--now requires a timezone offset')
    now = now.astimezone(ZoneInfo('America/New_York'))
    url = 'https://trading.hnghd.com/news/'
    request = Request(url, headers={'User-Agent': 'market-news-freshness/1.0', 'Cache-Control': 'no-cache'})
    try:
        with urlopen(request, timeout=30) as response:
            if response.status != 200 or 'text/html' not in response.headers.get('Content-Type', ''):
                raise ValueError('News index did not return HTTP 200 HTML')
            index = NewsIndex()
            index.feed(response.read().decode('utf-8'))
        missing = sorted(expected_editions(now) - index.editions)
        if missing:
            raise ValueError('Missing due editions: ' + ', '.join(f'{day} {kind}' for day, kind in missing))
    except Exception as error:
        print(f'::error::News freshness check failed: {error}', file=sys.stderr)
        print('Inspect the morning/evening automation enabled state, archive commits, and publisher run.', file=sys.stderr)
        return 1
    print(f'PASS: all {len(expected_editions(now))} due editions indexed at {now.isoformat()}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
