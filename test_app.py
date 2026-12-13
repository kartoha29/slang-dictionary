import json
import tempfile
from io import BytesIO
import unittest
from pathlib import Path
from unittest.mock import Mock

from app import make_server

ENTRY = {"term": "IMO", "meaning": "in my opinion", "translation": "по-моему",
         "example": "imo this song is great"}


class DictionaryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "dictionary.db"
        self.start_server()
        self.addCleanup(self.stop_server)

    def start_server(self):
        self.server = make_server(self.path, port=0)

    def stop_server(self):
        self.server.server_close()

    def request(self, route, payload=None):
        data = b"" if payload is None else json.dumps(payload).encode()
        method = "GET" if payload is None else "POST"
        headers = f"{method} {route} HTTP/1.0\r\nContent-Length: {len(data)}\r\n\r\n"
        socket = Mock()
        socket.makefile.return_value = BytesIO(headers.encode() + data)
        self.server.RequestHandlerClass(socket, ("127.0.0.1", 0), self.server)
        raw = b"".join(call.args[0] for call in socket.sendall.call_args_list)
        head, body = raw.split(b"\r\n\r\n", 1)
        return int(head.split()[1]), json.loads(body)

    def test_seed_list(self):
        status, rows = self.request("/entries")
        self.assertEqual(status, 200)
        self.assertEqual([row["term"] for row in rows], ["brb", "ikr", "ngl", "tbh", "tysm"])

    def test_case_insensitive_search(self):
        status, row = self.request("/entries/NGL")
        self.assertEqual(status, 200)
        self.assertEqual(row["meaning"], "not gonna lie")

    def test_missing_entry(self):
        self.assertEqual(self.request("/entries/missing")[0], 404)

    def test_create_and_persist(self):
        expected = dict(ENTRY, term="imo")
        self.assertEqual(self.request("/entries", ENTRY), (201, expected))
        self.assertIn(expected, self.request("/entries")[1])
        self.stop_server()
        self.start_server()
        self.assertEqual(self.request("/entries/imo"), (200, expected))

    def test_duplicate(self):
        self.assertEqual(self.request("/entries", ENTRY)[0], 201)
        self.assertEqual(self.request("/entries", dict(ENTRY, term="imo"))[0], 409)

    def test_invalid_entry(self):
        self.assertEqual(self.request("/entries", dict(ENTRY, example=" "))[0], 400)


if __name__ == "__main__":
    unittest.main()
