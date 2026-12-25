import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from unittest.mock import patch

from app.main import make_handler


class AppInsightsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), make_handler(None, {}))
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_page_and_data(self):
        with urllib.request.urlopen(self.base + '/insights') as response:
            self.assertIn(b'Sales Insights', response.read())
        with urllib.request.urlopen(self.base + '/insights/data') as response:
            insights = json.load(response)['insights']
        self.assertEqual(len(insights), 4)
        self.assertTrue(all(item['evidence'] and item['action'] for item in insights))

    def test_ai_requires_consent(self):
        request = urllib.request.Request(self.base + '/insights/ai', data=b'{"consent":false}',
                                         headers={'Content-Type': 'application/json'})
        with self.assertRaises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(request)
        self.assertEqual(error.exception.code, 400)
        error.exception.close()

    def test_public_demo_blocks_ai(self):
        with patch('app.main.PUBLIC_DEMO', True):
            for path in ('/insights/ai', '/insights/check'):
                request = urllib.request.Request(self.base + path, data=b'{}',
                    headers={'Content-Type': 'application/json'})
                with self.assertRaises(urllib.error.HTTPError) as error:
                    urllib.request.urlopen(request)
                self.assertEqual(error.exception.code, 403)
                error.exception.close()


if __name__ == '__main__':
    unittest.main()
