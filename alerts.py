
import urllib.request, urllib.parse, json, time
from config import TELEGRAM_ENABLED, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

def send_telegram_message(text):
    if not TELEGRAM_ENABLED:
        return
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        data = urllib.parse.urlencode({
            "chat_id": TELEGRAM_CHAT_ID,
            "text": text
        }).encode("utf-8")
        req = urllib.request.Request(url, data=data, method="POST")
        urllib.request.urlopen(req, timeout=10).read()
    except Exception as e:
        print("Telegram error:", e)

import json
import threading
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from bars import load_symbol_bars

ALERTS_FILE = Path(__file__).with_name("alerts.json")
_SCAN_INTERVAL_SECONDS = 5
_lock = threading.RLock()
_monitor_started = False


ALERT_TYPES = {
    "price_above",
    "price_below",
    "ema20_cross_above_ema50",
    "ema20_cross_below_ema50",
    "rsi_above",
    "rsi_below",
}
TIMEFRAMES = {"1m", "15m", "1d"}


def _default_store() -> Dict[str, Any]:
    return {
        "alerts": [],
        "events": [],
        "watchlists": [],
        "summaries": [],
        "status": {
            "last_alert_scan_at": None,
            "last_summary_check_at": None,
        },
    }


def _ensure_store_file() -> None:
    if not ALERTS_FILE.exists():
        ALERTS_FILE.write_text(json.dumps(_default_store(), ensure_ascii=False, indent=2), encoding="utf-8")


def _load_store() -> Dict[str, Any]:
    _ensure_store_file()
    try:
        store = json.loads(ALERTS_FILE.read_text(encoding="utf-8"))
        default = _default_store()
        for key, value in default.items():
            store.setdefault(key, value)
        if not isinstance(store.get("status"), dict):
            store["status"] = default["status"]
        return store
    except Exception:
        store = _default_store()
        ALERTS_FILE.write_text(json.dumps(store, ensure_ascii=False, indent=2), encoding="utf-8")
        return store


def _save_store(store: Dict[str, Any]) -> None:
    ALERTS_FILE.write_text(json.dumps(store, ensure_ascii=False, indent=2), encoding="utf-8")


def _safe_float(value: Any) -> Optional[float]:
    try:
        if value is None:
            return None
        return float(value)
    except Exception:
        return None


def _normalize_tf(value: str) -> str:
    return value if value in TIMEFRAMES else "1m"


def _normalize_alert_type(value: str) -> str:
    return value if value in ALERT_TYPES else "price_above"


def _normalize_symbols(value: Any) -> List[str]:
    if isinstance(value, list):
        raw = value
    else:
        raw = str(value or "").replace("\n", ",").split(",")
    seen = set()
    symbols: List[str] = []
    for item in raw:
        symbol = str(item).strip().upper()
        if not symbol or symbol in seen:
            continue
        seen.add(symbol)
        symbols.append(symbol)
    return symbols


def _now_ts() -> int:
    return int(time.time())


def list_alerts_payload() -> Dict[str, Any]:
    with _lock:
        store = _load_store()
        return {
            "alerts": store.get("alerts", []),
            "events": store.get("events", [])[-100:],
            "watchlists": store.get("watchlists", []),
            "summaries": store.get("summaries", [])[-50:],
            "status": store.get("status", {}),
            "count": len(store.get("alerts", [])),
        }


def create_alert(payload: Dict[str, Any]) -> Dict[str, Any]:
    symbol = str(payload.get("symbol", "")).strip().upper()
    if not symbol:
        return {"error": "رمز السهم مطلوب"}

    alert_type = _normalize_alert_type(str(payload.get("type", "price_above")).strip())
    tf = _normalize_tf(str(payload.get("tf", "1m")).strip())

    numeric_value: Optional[float] = None
    if alert_type in {"price_above", "price_below", "rsi_above", "rsi_below"}:
        numeric_value = _safe_float(payload.get("value"))
        if numeric_value is None:
            return {"error": "القيمة الرقمية مطلوبة لهذا النوع من التنبيه"}

    alert = {
        "id": uuid.uuid4().hex[:12],
        "symbol": symbol,
        "tf": tf,
        "type": alert_type,
        "value": numeric_value,
        "enabled": True,
        "created_at": _now_ts(),
        "last_triggered_at": None,
        "last_state": None,
        "trigger_count": 0,
    }

    with _lock:
        store = _load_store()
        store.setdefault("alerts", []).append(alert)
        _save_store(store)

    return {"ok": True, "alert": alert}


def delete_alert(alert_id: str) -> Dict[str, Any]:
    with _lock:
        store = _load_store()
        before = len(store.get("alerts", []))
        store["alerts"] = [a for a in store.get("alerts", []) if a.get("id") != alert_id]
        if len(store["alerts"]) == before:
            return {"error": "التنبيه غير موجود"}
        _save_store(store)
    return {"ok": True, "id": alert_id}


def toggle_alert(alert_id: str, enabled: bool) -> Dict[str, Any]:
    with _lock:
        store = _load_store()
        found = None
        for alert in store.get("alerts", []):
            if alert.get("id") == alert_id:
                alert["enabled"] = bool(enabled)
                found = alert
                break
        if not found:
            return {"error": "التنبيه غير موجود"}
        _save_store(store)
    return {"ok": True, "alert": found}


def clear_events() -> Dict[str, Any]:
    with _lock:
        store = _load_store()
        store["events"] = []
        _save_store(store)
    return {"ok": True}


def _evaluate_alert(alert: Dict[str, Any], bars: List[Dict[str, Any]]) -> Tuple[bool, Optional[str], Any]:
    if len(bars) < 2:
        return False, None, None

    prev_bar = bars[-2]
    last_bar = bars[-1]
    alert_type = alert.get("type")
    threshold = _safe_float(alert.get("value"))
    symbol = alert.get("symbol", "")
    tf = alert.get("tf", "")

    prev_close = _safe_float(prev_bar.get("close"))
    last_close = _safe_float(last_bar.get("close"))
    prev_rsi = _safe_float(prev_bar.get("rsi14"))
    last_rsi = _safe_float(last_bar.get("rsi14"))
    prev_ema20 = _safe_float(prev_bar.get("ema20"))
    last_ema20 = _safe_float(last_bar.get("ema20"))
    prev_ema50 = _safe_float(prev_bar.get("ema50"))
    last_ema50 = _safe_float(last_bar.get("ema50"))

    triggered = False
    message = None
    state = None

    if alert_type == "price_above" and threshold is not None and prev_close is not None and last_close is not None:
        state = last_close > threshold
        triggered = prev_close <= threshold < last_close
        if triggered:
            message = f"تنبيه اختراق: {symbol} على {tf} اخترق {threshold:.2f} وأغلق عند {last_close:.2f}"

    elif alert_type == "price_below" and threshold is not None and prev_close is not None and last_close is not None:
        state = last_close < threshold
        triggered = prev_close >= threshold > last_close
        if triggered:
            message = f"تنبيه كسر: {symbol} على {tf} كسر {threshold:.2f} وأغلق عند {last_close:.2f}"

    elif alert_type == "rsi_above" and threshold is not None and prev_rsi is not None and last_rsi is not None:
        state = last_rsi > threshold
        triggered = prev_rsi <= threshold < last_rsi
        if triggered:
            message = f"تنبيه RSI: {symbol} على {tf} صعد فوق {threshold:.2f} ووصل إلى {last_rsi:.2f}"

    elif alert_type == "rsi_below" and threshold is not None and prev_rsi is not None and last_rsi is not None:
        state = last_rsi < threshold
        triggered = prev_rsi >= threshold > last_rsi
        if triggered:
            message = f"تنبيه RSI: {symbol} على {tf} هبط تحت {threshold:.2f} ووصل إلى {last_rsi:.2f}"

    elif alert_type == "ema20_cross_above_ema50" and None not in {prev_ema20, last_ema20, prev_ema50, last_ema50}:
        state = last_ema20 > last_ema50
        triggered = prev_ema20 <= prev_ema50 and last_ema20 > last_ema50
        if triggered:
            message = f"تنبيه تقاطع: {symbol} على {tf} تقاطع EMA20 أعلى EMA50"

    elif alert_type == "ema20_cross_below_ema50" and None not in {prev_ema20, last_ema20, prev_ema50, last_ema50}:
        state = last_ema20 < last_ema50
        triggered = prev_ema20 >= prev_ema50 and last_ema20 < last_ema50
        if triggered:
            message = f"تنبيه تقاطع: {symbol} على {tf} تقاطع EMA20 أسفل EMA50"

    return triggered, message, state


def _append_event(store: Dict[str, Any], alert: Dict[str, Any], message: str, bar: Dict[str, Any]) -> None:
    event = {
        "id": uuid.uuid4().hex[:12],
        "alert_id": alert.get("id"),
        "symbol": alert.get("symbol"),
        "tf": alert.get("tf"),
        "type": alert.get("type"),
        "message": message,
        "time": f"{bar.get('date', '')} {bar.get('time', '')}".strip(),
        "created_at": _now_ts(),
    }
    events = store.setdefault("events", [])
    events.append(event)
    if len(events) > 300:
        store["events"] = events[-300:]


def scan_alerts_once() -> Dict[str, Any]:
    triggered_count = 0
    checked_count = 0
    with _lock:
        store = _load_store()
        changed = False
        alerts = store.get("alerts", [])

        for alert in alerts:
            if not alert.get("enabled", True):
                continue
            checked_count += 1
            try:
                data = load_symbol_bars(alert.get("symbol", ""), 250, alert.get("tf", "1m"))
                bars = data.get("bars", []) if isinstance(data, dict) else []
                if not bars:
                    continue
                triggered, message, state = _evaluate_alert(alert, bars)
                if alert.get("last_state") != state:
                    alert["last_state"] = state
                    changed = True
                if triggered and message:
                    alert["last_triggered_at"] = _now_ts()
                    alert["trigger_count"] = int(alert.get("trigger_count", 0)) + 1
                    _append_event(store, alert, message, bars[-1])
                    triggered_count += 1
                    changed = True
            except Exception:
                continue

        store.setdefault("status", {})["last_alert_scan_at"] = _now_ts()
        changed = True
        if changed:
            _save_store(store)
    return {"ok": True, "checked": checked_count, "triggered": triggered_count}


def create_watchlist(payload: Dict[str, Any]) -> Dict[str, Any]:
    name = str(payload.get("name", "")).strip()
    symbols = _normalize_symbols(payload.get("symbols", ""))
    tf = _normalize_tf(str(payload.get("tf", "1m")).strip())
    interval_minutes = payload.get("interval_minutes", 30)
    try:
        interval_minutes = max(5, int(interval_minutes))
    except Exception:
        interval_minutes = 30

    if not name:
        return {"error": "اسم القائمة مطلوب"}

    watchlist = {
        "id": uuid.uuid4().hex[:12],
        "name": name,
        "symbols": symbols,
        "tf": tf,
        "interval_minutes": interval_minutes,
        "enabled": True,
        "created_at": _now_ts(),
        "last_run_at": None,
        "last_summary_id": None,
    }

    with _lock:
        store = _load_store()
        store.setdefault("watchlists", []).append(watchlist)
        _save_store(store)
    return {"ok": True, "watchlist": watchlist}


def delete_watchlist(watchlist_id: str) -> Dict[str, Any]:
    with _lock:
        store = _load_store()
        before = len(store.get("watchlists", []))
        store["watchlists"] = [w for w in store.get("watchlists", []) if w.get("id") != watchlist_id]
        if len(store["watchlists"]) == before:
            return {"error": "القائمة غير موجودة"}
        _save_store(store)
    return {"ok": True, "id": watchlist_id}


def toggle_watchlist(watchlist_id: str, enabled: bool) -> Dict[str, Any]:
    with _lock:
        store = _load_store()
        found = None
        for item in store.get("watchlists", []):
            if item.get("id") == watchlist_id:
                item["enabled"] = bool(enabled)
                found = item
                break
        if not found:
            return {"error": "القائمة غير موجودة"}
        _save_store(store)
    return {"ok": True, "watchlist": found}


def add_symbol_to_watchlist(watchlist_id: str, symbol: str) -> Dict[str, Any]:
    symbol = str(symbol or '').strip().upper()
    if not symbol:
        return {"error": "رمز السهم مطلوب"}
    with _lock:
        store = _load_store()
        found = None
        for item in store.get("watchlists", []):
            if item.get("id") == watchlist_id:
                symbols = _normalize_symbols(item.get("symbols", []))
                if symbol not in symbols:
                    symbols.append(symbol)
                    item["symbols"] = symbols
                found = item
                break
        if not found:
            return {"error": "القائمة غير موجودة"}
        _save_store(store)
    return {"ok": True, "watchlist": found}


def _get_previous_daily_close(symbol: str) -> Optional[float]:
    daily = load_symbol_bars(symbol, 3, "1d")
    bars = daily.get("bars", []) if isinstance(daily, dict) else []
    if len(bars) >= 2:
        return _safe_float(bars[-2].get("close"))
    return None


def _build_summary_rows(watchlist: Dict[str, Any]) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    tf = watchlist.get("tf", "1m")
    for symbol in watchlist.get("symbols", []):
        if not str(symbol).strip():
            continue
        try:
            current = load_symbol_bars(symbol, 2, tf)
            bars = current.get("bars", []) if isinstance(current, dict) else []
            if not bars:
                continue
            last_bar = bars[-1]
            last_price = _safe_float(last_bar.get("close"))
            prev_daily_close = _get_previous_daily_close(symbol)
            pct_change = None
            if last_price is not None and prev_daily_close not in (None, 0):
                pct_change = ((last_price - prev_daily_close) / prev_daily_close) * 100.0
            rows.append({
                "symbol": symbol,
                "company_name": current.get("company_name", ""),
                "last_price": last_price,
                "previous_close": prev_daily_close,
                "change_pct": pct_change,
                "time": f"{last_bar.get('date', '')} {last_bar.get('time', '')}".strip(),
            })
        except Exception:
            continue
    return rows


def run_watchlist_summary(watchlist_id: str) -> Dict[str, Any]:
    with _lock:
        store = _load_store()
        watchlist = next((w for w in store.get("watchlists", []) if w.get("id") == watchlist_id), None)
        if not watchlist:
            return {"error": "القائمة غير موجودة"}

    rows = _build_summary_rows(watchlist)
    summary = {
        "id": uuid.uuid4().hex[:12],
        "watchlist_id": watchlist.get("id"),
        "watchlist_name": watchlist.get("name"),
        "tf": watchlist.get("tf"),
        "created_at": _now_ts(),
        "rows": rows,
    }

    with _lock:
        store = _load_store()
        summaries = store.setdefault("summaries", [])
        summaries.append(summary)
        if len(summaries) > 200:
            store["summaries"] = summaries[-200:]
        for item in store.get("watchlists", []):
            if item.get("id") == watchlist_id:
                item["last_run_at"] = summary["created_at"]
                item["last_summary_id"] = summary["id"]
                break
        store.setdefault("status", {})["last_summary_check_at"] = _now_ts()
        _save_store(store)
    return {"ok": True, "summary": summary}


def _check_due_watchlists() -> Dict[str, Any]:
    due_ids: List[str] = []
    with _lock:
        store = _load_store()
        now_ts = _now_ts()
        for item in store.get("watchlists", []):
            if not item.get("enabled", True):
                continue
            interval_seconds = int(item.get("interval_minutes", 30)) * 60
            last_run_at = item.get("last_run_at")
            if not last_run_at or now_ts - int(last_run_at) >= interval_seconds:
                due_ids.append(item.get("id"))
        store.setdefault("status", {})["last_summary_check_at"] = now_ts
        _save_store(store)

    ran = 0
    for watchlist_id in due_ids:
        result = run_watchlist_summary(watchlist_id)
        if result.get("ok"):
            ran += 1
    return {"ok": True, "ran": ran}


class _AlertMonitor(threading.Thread):
    daemon = True

    def run(self) -> None:
        while True:
            try:
                scan_alerts_once()
                _check_due_watchlists()
            except Exception:
                pass
            time.sleep(_SCAN_INTERVAL_SECONDS)


def start_alert_monitor() -> None:
    global _monitor_started
    with _lock:
        if _monitor_started:
            return
        _ensure_store_file()
        monitor = _AlertMonitor(name="metastock-alert-monitor")
        monitor.start()
        _monitor_started = True
