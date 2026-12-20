"""HTTP server and REST API for the Batch 9 Electronics & Digital Logic Toolkit.

Zero external dependencies: uses only Python's standard library.
Run with:
    python app.py
"""

from __future__ import annotations

from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import backend

STATIC_DIR = Path(__file__).resolve().parent / "static"


class ToolkitRequestHandler(BaseHTTPRequestHandler):
    """Serves REST API endpoints and static frontend assets."""

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        print(f"[Toolkit] {self.address_string()} - {format % args}")

    def _send_json(self, payload: dict | list, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict:
        length_str = self.headers.get("Content-Length", "0")
        try:
            length = int(length_str)
        except ValueError as exc:
            raise ValueError("Invalid Content-Length header.") from exc
        if length < 0 or length > 1_048_576:
            raise ValueError("Request body size out of allowed range.")
        if length == 0:
            return {}
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("Request body must be valid JSON.") from exc
        if not isinstance(data, dict):
            raise ValueError("JSON payload must be an object.")
        return data

    def _serve_static(self, request_path: str) -> None:
        rel_path = "index.html" if request_path in ("/", "") else request_path.lstrip("/")
        candidate = (STATIC_DIR / rel_path).resolve()

        # Prevent path traversal outside static/
        if not candidate.is_file() or STATIC_DIR.resolve() not in candidate.parents:
            self._send_json({"error": "Resource not found."}, status=HTTPStatus.NOT_FOUND)
            return

        content_type, _ = mimetypes.guess_type(str(candidate))
        if content_type is None:
            content_type = "application/octet-stream"
        if content_type.startswith("text/") or content_type in (
            "application/javascript",
            "application/json",
            "image/svg+xml",
        ):
            content_type = f"{content_type}; charset=utf-8"

        body = candidate.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/health":
            self._send_json({"status": "ok"})
            return

        if path == "/api/components":
            query = parse_qs(parsed.query).get("q", [""])[0]
            self._send_json({"components": backend.search_components(query)})
            return

        if path == "/api/history":
            self._send_json({"history": backend.load_history()})
            return

        if path == "/api/history/export":
            text = backend.export_history_text().encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header(
                "Content-Disposition",
                'attachment; filename="calculation_history.txt"',
            )
            self.send_header("Content-Length", str(len(text)))
            self.end_headers()
            self.wfile.write(text)
            return

        if path.startswith("/api/"):
            self._send_json({"error": "API endpoint not found."}, status=HTTPStatus.NOT_FOUND)
            return

        self._serve_static(path)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            data = self._read_json_body()

            if path == "/api/ohms-law":
                result = backend.calculate_ohms_law(
                    mode=data.get("mode", ""),
                    voltage=data.get("voltage"),
                    current=data.get("current"),
                    resistance=data.get("resistance"),
                )
            elif path == "/api/resistors":
                result = backend.calculate_resistor_combination(
                    mode=data.get("mode", ""),
                    resistors=data.get("resistors"),
                )
            elif path == "/api/time-period":
                result = backend.calculate_time_period(
                    frequency_hz=data.get("frequency_hz"),
                )
            elif path == "/api/duty-cycle":
                result = backend.calculate_duty_cycle(
                    on_time=data.get("on_time"),
                    total_period=data.get("total_period"),
                )
            elif path == "/api/pwm":
                result = backend.calculate_pwm_average_voltage(
                    supply_voltage=data.get("supply_voltage"),
                    duty_cycle_pct=data.get("duty_cycle_pct"),
                )
            elif path == "/api/logic-gate":
                result = backend.calculate_logic_gate(
                    gate=data.get("gate", ""),
                    input_a=data.get("a"),
                    input_b=data.get("b"),
                )
            else:
                self._send_json(
                    {"error": "API endpoint not found."},
                    status=HTTPStatus.NOT_FOUND,
                )
                return

        except ValueError as err:
            self._send_json({"error": str(err)}, status=HTTPStatus.BAD_REQUEST)
            return
        except OSError as err:
            self._send_json(
                {"error": f"Server storage error: {err}"},
                status=HTTPStatus.INTERNAL_SERVER_ERROR,
            )
            return

        self._send_json(result, status=HTTPStatus.OK)

    def do_DELETE(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/api/history":
            try:
                backend.clear_history()
                self._send_json({"history": [], "message": "History cleared."})
            except OSError as err:
                self._send_json(
                    {"error": f"Server storage error: {err}"},
                    status=HTTPStatus.INTERNAL_SERVER_ERROR,
                )
            return
        self._send_json({"error": "API endpoint not found."}, status=HTTPStatus.NOT_FOUND)


def create_server(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), ToolkitRequestHandler)


def main() -> None:
    host = os.environ.get("TOOLKIT_HOST", "127.0.0.1")
    port = int(os.environ.get("TOOLKIT_PORT", "8000"))
    server = create_server(host, port)
    print(f"Batch 9 Electronics Toolkit running at http://{host}:{port}")
    print("Press Ctrl+C to stop the server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
