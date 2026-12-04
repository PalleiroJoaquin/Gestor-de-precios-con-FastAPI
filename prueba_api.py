"""Prueba la API real con Uvicorn y una base SQLite temporal."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import unittest
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent

class SmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        work = TemporaryDirectory()
        cls.addClassCleanup(work.cleanup)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        cls.base = f"http://127.0.0.1:{port}"
        cls.log_path = log_path = Path(work.name) / "uvicorn.log"
        with log_path.open("w") as log:
            proc = subprocess.Popen(
                [sys.executable, "-m", "uvicorn", "main:app",
                 "--host", "127.0.0.1", "--port", str(port)],
                cwd=work.name, env={**os.environ, "PYTHONPATH": str(ROOT)},
                stdout=log, stderr=subprocess.STDOUT,
            )
        def stop():
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=5)
        cls.addClassCleanup(stop)
        for _ in range(100):
            if proc.poll() is not None:
                break
            try:
                if cls.request("GET", "/openapi.json")[0] == 200:
                    return
            except (URLError, TimeoutError):
                pass
            time.sleep(0.1)
        raise RuntimeError(log_path.read_text())

    @classmethod
    def request(cls, method, route, data=None):
        payload = None if data is None else json.dumps(data).encode()
        req = Request(cls.base + route, data=payload, method=method,
                      headers={"Content-Type": "application/json"})
        try:
            with urlopen(req, timeout=3) as resp:
                raw = resp.read()
                content = json.loads(raw) if resp.headers.get_content_type() == "application/json" else raw
                return resp.status, content
        except HTTPError as exc:
            with exc:
                raw = exc.read()
                if exc.code >= 500:
                    time.sleep(0.15)  # deja que Uvicorn escriba el traceback
                    raise AssertionError(f"HTTP {exc.code}: {raw!r}\n{cls.log_path.read_text()}") from exc
                return exc.code, json.loads(raw)

    def test_swagger(self):
        status, body = self.request("GET", "/docs")
        self.assertEqual(status, 200)
        self.assertIn(b"Swagger UI", body)

    def test_search_and_bulk_increase(self):
        def create(name, category, price):
            status, product = self.request("POST", "/products", {
                "name": name, "category": category, "cost": price / 2, "price": price,
            })
            self.assertEqual(status, 200, product)
            return product["id"]

        def get(route):
            status, result = self.request("GET", route)
            self.assertEqual(status, 200, result)
            return result

        mate = create("Mate amargo", "infusiones", 100)
        taza = create("Taza de ceramica", "bazar", 200)
        self.assertEqual([p["id"] for p in get("/products/search?name=MATE")], [mate])
        self.assertEqual(get("/products/search?name=inexistente"), [])
        self.assertEqual(self.request("GET", "/products/99999")[0], 404)

        adjustment = {"percentage": 10, "category": "infusiones", "reason": "prueba"}
        status, simulation = self.request("POST", "/products/increase?dry_run=true", adjustment)
        self.assertEqual(status, 200, simulation)
        self.assertEqual(simulation["updated"], 1)
        self.assertEqual(simulation["sample"][0]["new_price"], 110)
        self.assertEqual(get(f"/products/{mate}")["price"], 100)
        self.assertEqual(get(f"/products/{mate}/history"), [])

        status, result = self.request("POST", "/products/increase", adjustment)
        self.assertEqual(status, 200, result)
        self.assertEqual(result["updated"], 1)
        self.assertEqual(get(f"/products/{mate}")["price"], 110)
        self.assertEqual(get(f"/products/{taza}")["price"], 200)
        history = get(f"/products/{mate}/history")
        self.assertEqual(len(history), 1)
        self.assertEqual((history[0]["old_price"], history[0]["new_price"], history[0]["reason"]),
                         (100, 110, "prueba"))

if __name__ == "__main__":
    unittest.main(verbosity=2)

