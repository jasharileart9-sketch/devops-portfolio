import http.client
import json
import unittest
from threading import Thread
from probe import check
from server import create_server


class HealthTests(unittest.TestCase):
    def setUp(self):
        self.server = create_server(port=0)
        self.port = self.server.server_port
        worker = Thread(target=self.server.serve_forever, args=(0.02,), daemon=True)
        worker.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(worker.join, 2)
        self.addCleanup(self.server.shutdown)

    def request(self, path):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=2)
        try:
            conn.request("GET", path)
            res = conn.getresponse()
            return res.status, json.loads(res.read())["status"]
        finally:
            conn.close()

    def test_normal(self):
        self.assertEqual(self.request("/ready"), (200, "ready"))
        self.assertTrue(check(self.port))

    def test_maintenance(self):
        self.server.maintenance = True
        self.assertEqual(self.request("/live"), (200, "alive"))
        self.assertEqual(self.request("/ready"), (503, "maintenance"))
        self.assertFalse(check(self.port))

    def test_recovery(self):
        self.server.maintenance = True
        self.assertFalse(check(self.port))
        self.server.maintenance = False
        self.assertTrue(check(self.port))

    def test_unknown_path(self):
        self.assertEqual(self.request("/missing"), (404, "unknown route"))


if __name__ == "__main__":
    unittest.main()
