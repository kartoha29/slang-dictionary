import json
import os
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

FIELDS = ("term", "meaning", "translation", "example")


def make_server(db_path, host="127.0.0.1", port=8000):
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    seed = json.loads(Path(__file__).with_name("seed.json").read_text(encoding="utf-8"))
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS entries (
            term TEXT PRIMARY KEY NOT NULL, meaning TEXT NOT NULL,
            translation TEXT NOT NULL, example TEXT NOT NULL
        )""")
        db.executemany("INSERT OR IGNORE INTO entries VALUES (?, ?, ?, ?)",
                       [tuple(row[key] for key in FIELDS) for row in seed])

    class Handler(BaseHTTPRequestHandler):
        def send_json(self, status, value=None):
            data = b"" if value is None else json.dumps(value, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_OPTIONS(self):
            self.send_json(204)

        def do_GET(self):
            route = urlsplit(self.path).path
            with closing(sqlite3.connect(path)) as db:
                db.row_factory = sqlite3.Row
                if route == "/entries":
                    rows = db.execute("SELECT * FROM entries ORDER BY term")
                    return self.send_json(200, [dict(row) for row in rows])
                prefix = "/entries/"
                if route.startswith(prefix) and "/" not in route[len(prefix):]:
                    term = unquote(route[len(prefix):]).strip().lower()
                    row = db.execute("SELECT * FROM entries WHERE term = ?", (term,)).fetchone()
                    if row is not None:
                        return self.send_json(200, dict(row))
            self.send_json(404, {"detail": "Entry or route not found"})

        def do_POST(self):
            if urlsplit(self.path).path != "/entries":
                return self.send_json(404, {"detail": "Route not found"})
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 16384:
                    raise ValueError()
                payload = json.loads(self.rfile.read(size))
                if not isinstance(payload, dict) or set(payload) != set(FIELDS):
                    raise ValueError()
                if any(not isinstance(payload[key], str) or not payload[key].strip()
                       for key in FIELDS):
                    raise ValueError()
                entry = {key: payload[key].strip() for key in FIELDS}
                entry["term"] = entry["term"].lower()
                if "/" in entry["term"]:
                    raise ValueError()
            except ValueError:
                return self.send_json(400, {"detail": "Expected four non-empty text fields and a term without /"})

            try:
                with closing(sqlite3.connect(path)) as db, db:
                    db.execute("INSERT INTO entries VALUES (?, ?, ?, ?)",
                               tuple(entry[key] for key in FIELDS))
            except sqlite3.IntegrityError:
                return self.send_json(409, {"detail": "Entry already exists"})
            self.send_json(201, entry)

    return ThreadingHTTPServer((host, port), Handler)


if __name__ == "__main__":
    with make_server(os.getenv("DICTIONARY_DB", "data/dictionary.db"),
                     os.getenv("HOST", "127.0.0.1")) as server:
        server.serve_forever()
