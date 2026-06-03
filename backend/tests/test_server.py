import unittest
import threading
import time
import json
import urllib.request
from http.server import HTTPServer
from backend.server import VeritasHTTPServerHandler

class TestServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # We start the server on a test port (e.g. 8999) in a background thread
        cls.port = 8999
        cls.server = HTTPServer(('127.0.0.1', cls.port), VeritasHTTPServerHandler)
        cls.server_thread = threading.Thread(target=cls.server.serve_forever)
        cls.server_thread.daemon = True
        cls.server_thread.start()
        # Give the server a small moment to bind
        time.sleep(0.5)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.server_thread.join()

    def test_get_factchecks(self):
        url = f"http://127.0.0.1:{self.port}/api/factchecks"
        response = urllib.request.urlopen(url)
        self.assertEqual(response.status, 200)
        
        data = json.loads(response.read().decode('utf-8'))
        self.assertIsInstance(data, list)
        self.assertTrue(len(data) > 0)
        self.assertIn("claim", data[0])
        self.assertIn("verdict", data[0])

    def test_post_analyze(self):
        url = f"http://127.0.0.1:{self.port}/api/analyze"
        payload = {
            "text": "Secret 5G towers cause COVID-19! Miracle bleach juice cures it instantly.",
            "url": "https://www.infowars.com/fake-news-report"
        }
        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(
            url, 
            data=data, 
            headers={'Content-Type': 'application/json'}
        )
        
        response = urllib.request.urlopen(req)
        self.assertEqual(response.status, 200)
        
        res_body = json.loads(response.read().decode('utf-8'))
        self.assertTrue(res_body["success"])
        self.assertEqual(res_body["classification"], "FAKE")
        self.assertLess(res_body["credibility_score"], 50)
        self.assertEqual(res_body["source_reputation"]["domain"], "infowars.com")
        self.assertEqual(res_body["source_reputation"]["rating"], "LOW_CREDIBILITY")
        self.assertGreater(len(res_body["fact_check_matches"]), 0)

if __name__ == "__main__":
    unittest.main()
