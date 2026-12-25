import csv
import io
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from src.analytics import summarize, make_insights
from src.ai_insights import explain_insights, check_connection


class InsightTests(unittest.TestCase):
    def test_summary_and_recommendations(self):
        rows = [
            ['A', '2020-01-01', 'Office', 'West', 'Consumer', '100', '20', '0.1'],
            ['A', '2020-01-02', 'Office', 'West', 'Consumer', '50', '-10', '0.3'],
            ['B', '2020-02-01', 'Tech', 'East', 'Corporate', '200', '40', '0'],
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'sales.csv'
            with path.open('w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['Order ID', 'Order Date', 'Category', 'Region', 'Segment', 'Sales', 'Profit', 'Discount'])
                writer.writerows(rows)
            summary = summarize(path)
        self.assertEqual(summary['total']['sales'], 350)
        self.assertEqual(summary['total']['profit'], 50)
        self.assertEqual(summary['total']['orders'], 2)
        self.assertEqual(summary['region']['West']['profit'], 10)
        insights = make_insights(summary)
        self.assertEqual(len(insights), 4)
        self.assertIn('Tech', insights[0]['evidence'])
        self.assertIn('West', insights[1]['evidence'])

    def test_ai_requires_key(self):
        with patch.dict('os.environ', {}, clear=True):
            with self.assertRaisesRegex(ValueError, 'OPENAI_API_KEY'):
                explain_insights([])
            with self.assertRaisesRegex(ValueError, 'No API key'):
                check_connection()

    def test_api_errors_are_safe_and_actionable(self):
        error = urllib.error.HTTPError('https://api.openai.com', 429, 'limited', {},
            io.BytesIO(b'{"error":{"code":"insufficient_quota"}}'))
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-only'}), \
             patch('urllib.request.urlopen', side_effect=error):
            with self.assertRaisesRegex(ValueError, 'quota exhausted'):
                explain_insights([])


if __name__ == '__main__':
    unittest.main()
