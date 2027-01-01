import json
import unittest
from pathlib import Path


def duration(seconds):
    hours, remainder = divmod(round(seconds), 3600)
    minutes, seconds = divmod(remainder, 60)
    return f'{hours}h {minutes}m' + (f' {seconds}s' if seconds else '')


class GalleryTest(unittest.TestCase):
    def test_published_exposures(self):
        images = json.loads(Path('data/data.json').read_text())
        self.assertTrue(images)
        for image in images:
            with self.subTest(src=image['src']):
                html = (Path('public/gallery') / image['src'] / 'index.html').read_text()
                filters = image.get('filters', [])
                self.assertEqual(html.count('>Exposure details<'), int(bool(filters)))
                if not filters:
                    continue
                frames = image['frames']
                totals = image.get('totalIntegrationSeconds', {})
                times = [totals[k] if k in totals else frames[k] * image['integrationSeconds'][k]
                         for k in filters]
                self.assertIn(duration(sum(times)), html)
                self.assertIn(f'{sum(frames[k] for k in filters):,} frames', html)
                for seconds in times:
                    self.assertIn(duration(seconds), html)
