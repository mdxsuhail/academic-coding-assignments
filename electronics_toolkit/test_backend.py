"""Automated unit and API integration tests for the Batch 9 Electronics Toolkit."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import app as toolkit_app
import backend


class BackendUnitTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self._orig_dir = backend.HISTORY_DIR
        self._orig_json = backend.HISTORY_JSON
        self._orig_txt = backend.HISTORY_TXT
        tmp = Path(self._tmpdir.name)
        backend.HISTORY_DIR = tmp
        backend.HISTORY_JSON = tmp / "calculation_history.json"
        backend.HISTORY_TXT = tmp / "calculation_history.txt"

    def tearDown(self) -> None:
        backend.HISTORY_DIR = self._orig_dir
        backend.HISTORY_JSON = self._orig_json
        backend.HISTORY_TXT = self._orig_txt
        self._tmpdir.cleanup()

    def test_ohms_law_modes(self) -> None:
        cur = backend.calculate_ohms_law("current", voltage=12, resistance=6)
        self.assertAlmostEqual(cur["current_a"], 2.0)
        self.assertAlmostEqual(cur["power_w"], 24.0)

        volt = backend.calculate_ohms_law("voltage", current=0.5, resistance=200)
        self.assertAlmostEqual(volt["voltage_v"], 100.0)

        res = backend.calculate_ohms_law("resistance", voltage=9, current=0.003)
        self.assertAlmostEqual(res["resistance_ohm"], 3000.0)

    def test_ohms_law_validation(self) -> None:
        with self.assertRaises(ValueError):
            backend.calculate_ohms_law("current", voltage=5, resistance=0)
        with self.assertRaises(ValueError):
            backend.calculate_ohms_law("voltage", current=-1, resistance=10)
        with self.assertRaises(ValueError):
            backend.calculate_ohms_law("invalid", voltage=5, resistance=10)

    def test_resistor_combinations(self) -> None:
        series = backend.calculate_resistor_combination("series", [100, 220, 330])
        self.assertAlmostEqual(series["equivalent_ohm"], 650.0)

        parallel = backend.calculate_resistor_combination("parallel", [100, 100])
        self.assertAlmostEqual(parallel["equivalent_ohm"], 50.0)

        with self.assertRaises(ValueError):
            backend.calculate_resistor_combination("series", [100])
        with self.assertRaises(ValueError):
            backend.calculate_resistor_combination("parallel", [100, 0])

    def test_time_period_and_duty_and_pwm(self) -> None:
        tp = backend.calculate_time_period(50)
        self.assertAlmostEqual(tp["period_s"], 0.02)
        self.assertAlmostEqual(tp["period_ms"], 20.0)
        with self.assertRaises(ValueError):
            backend.calculate_time_period(0)

        dc = backend.calculate_duty_cycle(0.005, 0.01)
        self.assertAlmostEqual(dc["duty_cycle_pct"], 50.0)
        with self.assertRaises(ValueError):
            backend.calculate_duty_cycle(0.012, 0.01)

        pwm = backend.calculate_pwm_average_voltage(5, 50)
        self.assertAlmostEqual(pwm["average_voltage_v"], 2.5)
        with self.assertRaises(ValueError):
            backend.calculate_pwm_average_voltage(5, 120)

    def test_logic_gates(self) -> None:
        self.assertEqual(backend.calculate_logic_gate("NOT", 0)["output"], 1)
        self.assertEqual(backend.calculate_logic_gate("NOT", 1)["output"], 0)
        self.assertEqual(backend.calculate_logic_gate("XOR", 1, 0)["output"], 1)
        self.assertEqual(backend.calculate_logic_gate("NAND", 1, 1)["output"], 0)
        self.assertEqual(backend.calculate_logic_gate("NOR", 0, 0)["output"], 1)
        self.assertEqual(backend.calculate_logic_gate("XNOR", 1, 1)["output"], 1)

        with self.assertRaises(ValueError):
            backend.calculate_logic_gate("AND", 2, 1)

    def test_component_search_and_history(self) -> None:
        all_items = backend.search_components("")
        self.assertGreaterEqual(len(all_items), 8)
        led = backend.search_components("LED")
        self.assertTrue(any(item["name"] == "LED" for item in led))

        backend.calculate_ohms_law("current", voltage=10, resistance=5)
        history = backend.load_history()
        self.assertEqual(len(history), 1)
        txt = backend.export_history_text()
        self.assertIn("Ohm's Law", txt)
        self.assertNotIn("\\n", txt)

        backend.clear_history()
        self.assertEqual(backend.load_history(), [])


class ApiIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self._orig_dir = backend.HISTORY_DIR
        self._orig_json = backend.HISTORY_JSON
        self._orig_txt = backend.HISTORY_TXT
        tmp = Path(self._tmpdir.name)
        backend.HISTORY_DIR = tmp
        backend.HISTORY_JSON = tmp / "calculation_history.json"
        backend.HISTORY_TXT = tmp / "calculation_history.txt"

        self.server = toolkit_app.create_server("127.0.0.1", 0)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        backend.HISTORY_DIR = self._orig_dir
        backend.HISTORY_JSON = self._orig_json
        backend.HISTORY_TXT = self._orig_txt
        self._tmpdir.cleanup()

    def _request(self, method: str, path: str, body: dict | None = None):
        url = f"http://127.0.0.1:{self.port}{path}"
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
        with urlopen(req, timeout=5) as resp:
            return resp.status, resp.read().decode("utf-8")

    def test_end_to_end_api_and_static_ui(self) -> None:
        status, html = self._request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("ECE Lab Toolkit", html)

        status, body = self._request("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["status"], "ok")

        status, body = self._request("POST", "/api/ohms-law", {"mode": "current", "voltage": 12, "resistance": 6})
        self.assertEqual(status, 200)
        self.assertAlmostEqual(json.loads(body)["current_a"], 2.0)

        status, body = self._request("POST", "/api/resistors", {"mode": "parallel", "resistors": [100, 100]})
        self.assertEqual(status, 200)
        self.assertAlmostEqual(json.loads(body)["equivalent_ohm"], 50.0)

        status, body = self._request("GET", "/api/history")
        self.assertEqual(status, 200)
        self.assertEqual(len(json.loads(body)["history"]), 2)

        with self.assertRaises(HTTPError) as ctx:
            self._request("POST", "/api/time-period", {"frequency_hz": 0})
        self.assertEqual(ctx.exception.code, 400)

        # Path traversal protection
        with self.assertRaises(HTTPError) as ctx:
            self._request("GET", "/../backend.py")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
