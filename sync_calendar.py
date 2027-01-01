"""Update the embedded public dates only. No API key, browser or runtime dependencies."""
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen
import json
import re

SOURCE = 'https://schoolagent.qiuzizhao.com/calendar'
PAGE = Path(__file__).parent / 'docs' / 'index.html'
MARKER = '<script id="dates" type="application/json">'
FIRST_YEAR = 2027
NAMES = {'元旦', '春节', '清明节', '劳动节', '端午节', '中秋节', '国庆节'}
VACATIONS = {'寒假', '暑假'}


def extract(text):
    if text.count(MARKER) != 1:
        raise ValueError('missing or ambiguous calendar')
    return json.loads(text.split(MARKER, 1)[1].split('</script>', 1)[0])


def day(value):
    d = date.fromisoformat(value)
    if d.isoformat() != value:
        raise ValueError('expected ISO date')
    return d


def sanitize(raw):
    # Rebuild from an allowlist. No remote HTML, scripts, time stamps or arbitrary metadata.
    result = {}
    for field in ('school', 'national'):
        values = raw[field]
        if not values or not all(type(y) is int and 2000 <= y < 2100 for y in values):
            raise ValueError('invalid calendar years')
        result[field] = sorted(y for y in set(values) if y >= FIRST_YEAR)
        if not result[field]:
            raise ValueError('no supported calendar years')
    result['years'] = sorted(set(result['school'] + result['national']))
    shifts = [d for d in map(day, raw['makeup']) if d.year >= FIRST_YEAR]
    if len(set(shifts)) != len(shifts) or any(d.year not in result['national'] or d.weekday() < 5 for d in shifts):
        raise ValueError('invalid make-up dates')
    result['makeup'] = sorted(d.isoformat() for d in shifts)
    spans, seen, last = [], {}, {}
    for item in sorted(raw['periods'], key=lambda p: p['start']):
        start, end = day(item['start']), day(item['end'])
        if end.year < FIRST_YEAR:
            continue
        name, provisional = item['name'], item['provisional']
        school = name in VACATIONS
        category = 'school' if school else 'national'
        key = (category, end.year)
        labels = name.split('、')
        days = (end-start).days + 1
        if (end.year not in result[category] or item['school'] is not school
                or type(provisional) is not bool or (provisional and name != '暑假')
                or not 1 <= days <= (90 if school else 16) or days != item['days']
                or start <= last.get(category, date.min)
                or not school and any(start <= d <= end for d in shifts)):
            raise ValueError('inconsistent date range')
        for label in labels:
            if label not in (VACATIONS if school else NAMES) or label in seen.setdefault(key, set()):
                raise ValueError('unexpected or duplicate name')
            seen[key].add(label)
        last[category] = end
        spans.append(dict(name=name, start=start.isoformat(), end=end.isoformat(),
                          days=days, school=school, provisional=provisional))
    for category, required in [('national', NAMES), ('school', VACATIONS)]:
        for year in result[category]:
            if seen.get((category, year)) != required:
                raise ValueError('incomplete calendar')
    result['periods'] = spans
    return result


def update(text, raw):
    new = sanitize(raw)
    before, rest = text.split(MARKER)
    previous, after = rest.split('</script>', 1)
    if previous != '__CALENDAR_DATES__':
        old = json.loads(previous)
        if any(not set(old[k]).issubset(new[k]) for k in ('national', 'school', 'makeup')):
            raise ValueError('calendar would lose published dates')
        for p in old['periods']:
            if p in new['periods']:
                continue
            if p['provisional'] and any(n['name'] == '暑假' and n['start'] == p['start']
                                        and not n['provisional'] for n in new['periods']):
                continue
            raise ValueError('published dates changed unexpectedly')
    payload = json.dumps(new, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    return before + MARKER + payload + '</script>' + after


def main():
    with urlopen(Request(SOURCE, headers={'User-Agent': 'ShenzhenSchoolCalendar/1.0'}), timeout=30) as response:
        if response.url != SOURCE or response.status != 200:
            raise ValueError('unexpected response')
        data = extract(response.read(500_000).decode())
    original = PAGE.read_text(encoding='utf-8')
    updated = update(original, data)
    if original != updated:
        PAGE.write_text(updated, encoding='utf-8')
        print('Updated public calendar dates.')
    else:
        print('No changes.')


if __name__ == '__main__':
    main()
