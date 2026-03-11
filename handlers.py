import json
from urllib.parse import urlparse, parse_qs
from http.server import BaseHTTPRequestHandler

from templates import HTML_PAGE, MONITOR_PAGE
from bars import load_market_data, load_symbol_bars
from config import MAX_BARS_DEFAULT
from alerts import (
    list_alerts_payload,
    create_alert,
    delete_alert,
    toggle_alert,
    clear_events,
    scan_alerts_once,
    create_watchlist,
    delete_watchlist,
    toggle_watchlist,
    run_watchlist_summary,
    add_symbol_to_watchlist,
)


class Handler(BaseHTTPRequestHandler):
    def safe_write(self, payload: bytes):
        try:
            self.wfile.write(payload)
        except (ConnectionAbortedError, BrokenPipeError, ConnectionResetError):
            pass

    def _send_json(self, payload_obj, status=200):
        payload = json.dumps(payload_obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.safe_write(payload)

    def _read_json(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except Exception:
            length = 0
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            return json.loads(raw.decode("utf-8"))
        except Exception:
            return {}

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/":
            payload = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.safe_write(payload)
            return

        if parsed.path == "/monitor":
            payload = MONITOR_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.safe_write(payload)
            return

        if parsed.path == "/api/data":
            qs = parse_qs(parsed.query)
            tf = qs.get("tf", ["1m"])[0]
            self._send_json(load_market_data(tf))
            return

        if parsed.path == "/api/bars":
            qs = parse_qs(parsed.query)
            symbol = qs.get("symbol", [""])[0]
            tf = qs.get("tf", ["1m"])[0]
            try:
                limit = int(qs.get("limit", [str(MAX_BARS_DEFAULT)])[0])
            except Exception:
                limit = MAX_BARS_DEFAULT
            self._send_json(load_symbol_bars(symbol, limit, tf))
            return

        if parsed.path == "/api/alerts":
            self._send_json(list_alerts_payload())
            return

        self.send_response(404)
        self.end_headers()

    def do_POST(self):
        parsed = urlparse(self.path)
        payload = self._read_json()

        if parsed.path == "/api/alerts":
            self._send_json(create_alert(payload), 200)
            return

        if parsed.path == "/api/alerts/toggle":
            self._send_json(toggle_alert(str(payload.get("id", "")), bool(payload.get("enabled", True))), 200)
            return

        if parsed.path == "/api/alerts/clear-events":
            self._send_json(clear_events(), 200)
            return

        if parsed.path == "/api/alerts/scan-now":
            self._send_json(scan_alerts_once(), 200)
            return

        if parsed.path == "/api/watchlists":
            self._send_json(create_watchlist(payload), 200)
            return

        if parsed.path == "/api/watchlists/toggle":
            self._send_json(toggle_watchlist(str(payload.get("id", "")), bool(payload.get("enabled", True))), 200)
            return

        if parsed.path == "/api/watchlists/run":
            self._send_json(run_watchlist_summary(str(payload.get("id", ""))), 200)
            return

        if parsed.path == "/api/watchlists/add-symbol":
            self._send_json(add_symbol_to_watchlist(str(payload.get("id", "")), str(payload.get("symbol", ""))), 200)
            return

        self.send_response(404)
        self.end_headers()

    def do_DELETE(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)

        if parsed.path == "/api/alerts":
            self._send_json(delete_alert(qs.get("id", [""])[0]), 200)
            return

        if parsed.path == "/api/watchlists":
            self._send_json(delete_watchlist(qs.get("id", [""])[0]), 200)
            return

        self.send_response(404)
        self.end_headers()
