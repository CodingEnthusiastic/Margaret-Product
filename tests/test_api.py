import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from server import Handler, SESSIONS


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
        SESSIONS.clear()

    def post(self, path, data, headers=None):
        req = Request(self.base + path, json.dumps(data).encode(),
                      {"Content-Type": "application/json", **(headers or {})})
        with urlopen(req) as response:
            return json.load(response)

    def test_full_session(self):
        with urlopen(self.base) as response:
            self.assertIn(b"Conversation with Margaret", response.read())
        token = self.post("/api/session", {})["session"]
        turn = self.post("/api/turn", {"session": token, "text": "Would you like a towel?"})
        self.assertEqual(turn["state"]["preferences"], ["privacy"])
        end = self.post("/api/end", {"session": token})
        self.assertIn("feedback", end)
        with self.assertRaises(HTTPError) as err:
            self.post("/api/turn", {"session": token, "text": "Hello"})
        self.assertEqual(err.exception.code, 404)

    def test_cross_origin_rejected(self):
        with self.assertRaises(HTTPError) as err:
            self.post("/api/session", {}, {"Origin": "https://example.com"})
        self.assertEqual(err.exception.code, 403)
