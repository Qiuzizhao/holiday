import copy
import struct
import unittest

from sync_calendar import PAGE, extract, sanitize, update


class CalendarTests(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding='utf-8')
        self.data = extract(self.html)

    def test_static_page(self):
        self.assertEqual(sanitize(self.data), self.data)
        self.assertEqual(update(self.html, self.data), self.html)
        self.assertIn('<title>加班指南</title>', self.html)
        self.assertIn('<h1>加班指南</h1>', self.html)
        self.assertIn('beijingDate()', self.html)
        for text in ('清单', '月历', '寒暑假', '调休上班日'):
            self.assertIn(text, self.html)
        for text in ('<footer', '国务院办公厅放假安排', '寒暑假日期适用于', '打印', '分享', 'navigator.clipboard', '义务教育阶段', '<script src=', 'fetch(', '__CALENDAR_DATES__', '/api/'):
            self.assertNotIn(text, self.html)

    def test_link_preview(self):
        base = 'https://qiuzizhao.github.io/holiday/'
        self.assertIn(f'property="og:url" content="{base}"', self.html)
        self.assertIn(f'property="og:image" content="{base}share.png"', self.html)
        self.assertIn('property="og:title" content="加班指南"', self.html)
        self.assertIn('rel="apple-touch-icon"', self.html)
        self.assertIn("img-src 'self'", self.html)
        for name, size in [('share', 1024), ('apple-touch-icon', 180), ('favicon', 32)]:
            self.assertIn(f'./{name}.png', self.html)
            data = PAGE.with_name(name + '.png').read_bytes()
            self.assertEqual(data[:8], bytes.fromhex('89504e470d0a1a0a'))
            self.assertEqual(struct.unpack('>II', data[16:24]), (size, size))
        for url in (base + 'share.png', base):
            self.html = self.html.replace('"' + url + '"', '""')
        self.assertNotIn('https://', self.html)

    def test_exclude_2026_on_sync(self):
        self.assertNotIn('2026', self.html)
        sample = copy.deepcopy(self.data)
        for field in ('school', 'national', 'years'):
            sample[field].append(2026)
        sample['makeup'].append('2026-01-04')
        sample['periods'].append(dict(name='元旦', start='2026-01-01', end='2026-01-03',
                                      days=3, school=False, provisional=False))
        self.assertEqual(update(self.html, sample), self.html)

    def test_ignore_unrelated_fields(self):
        self.data['today'] = '2000-01-01'
        self.data['periods'][0]['extra'] = '</script>'
        self.assertEqual(update(self.html, self.data), self.html)

    def test_invalid_data_keeps_previous_page(self):
        for field, value in [('days', 99), ('name', '<script>'), ('end', '2000-02-31')]:
            sample = copy.deepcopy(self.data)
            sample['periods'][0][field] = value
            with self.assertRaises(ValueError):
                update(self.html, sample)
        for field in ['periods', 'makeup']:
            sample = copy.deepcopy(self.data)
            sample[field].pop()
            with self.assertRaises(ValueError):
                update(self.html, sample)

    def test_overlap(self):
        self.assertIn('2027-01-31', self.data['makeup'])
        labels = {p['name'] for p in self.data['periods'] if p['start'] <= '2027-02-05' <= p['end']}
        self.assertEqual(labels, {'春节', '寒假'})
