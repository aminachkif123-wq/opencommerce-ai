import json
import threading
import unittest
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from app import Handler, generate

class APITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.root = f"http://127.0.0.1:{cls.server.server_port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
    def post(self, payload, headers=None):
        return json.load(urlopen(Request(self.root+"/api/run", json.dumps(payload).encode(), {"Content-Type":"application/json", **(headers or {})})))
    def test_home(self):
        with urlopen(self.root) as r:
            self.assertIn(b"OpenCommerce AI", r.read())
    def test_calculator(self):
        self.assertEqual(self.post({"tool":"margin","data":{"price":10}})["mode"], "offline")
    def test_bad_tool(self):
        with self.assertRaises(HTTPError) as e:
            self.post({"tool":"bad"})
        self.assertEqual(e.exception.code, 400)
    def test_origin(self):
        with self.assertRaises(HTTPError) as e:
            self.post({"tool":"copy"}, {"Origin":"https://example.com"})
        self.assertEqual(e.exception.code, 403)
    def test_status(self):
        with patch("app.ollama_json", return_value={"models":[{"name":"test:1b"}]}):
            self.assertEqual(json.load(urlopen(self.root+"/api/status"))["models"],["test:1b"])
    def test_ai(self):
        with patch("app.ollama_json", return_value={"response":"Local output"}) as mocked:
            result = self.post({"tool":"copy","data":{"name":"Lamp"},"ai":True,"model":"test:1b"})
            self.assertEqual(result, {"output":"Local output","mode":"ollama"})
            self.assertEqual(mocked.call_args.args[0], "/api/generate")
    def test_model_validation(self):
        with self.assertRaises(ValueError): generate("copy", {"name":"Lamp"}, "invalid model!")
