import json
import re
import struct
from datetime import datetime, timedelta
from config import COMPANIES_PATH


def normalize_symbol(symbol: str) -> str:
    s = (symbol or "").strip().upper()
    if s.endswith(".SR"):
        s = s[:-3]
    return s


def load_company_names():
    if not COMPANIES_PATH.exists():
        return {}
    try:
        raw = json.loads(COMPANIES_PATH.read_text(encoding="utf-8"))
        return {normalize_symbol(k): str(v).strip() for k, v in raw.items()}
    except Exception:
        return {}


def clean_symbol_field(b: bytes) -> str:
    if not b:
        return ""
    b = b.split(b"\x00", 1)[0]
    text = b.decode("latin-1", errors="ignore")
    text = "".join(ch for ch in text if ch.isprintable())
    return text.strip().strip("\x00").strip()


def clean_name_field(b: bytes) -> str:
    if not b:
        return ""
    b = b.split(b"\x00", 1)[0]
    for enc in ("cp1256", "windows-1256", "latin-1"):
        try:
            text = b.decode(enc, errors="ignore")
            text = "".join(ch for ch in text if ch.isprintable() or ch.isspace())
            text = text.strip().strip("\x00").strip()
            if text:
                return text
        except Exception:
            pass
    return ""


def mbf32_to_float(b: bytes) -> float:
    if len(b) != 4 or b == b"\x00\x00\x00\x00":
        return 0.0
    ba = bytearray(b)
    man = struct.unpack("<H", ba[2:4])[0]
    if man == 0:
        return 0.0
    exp = (man & 0xFF00) - 0x0200
    man = (man & 0x007F) | ((man << 8) & 0x8000)
    man |= (exp >> 1)
    out = bytes([ba[0], ba[1], man & 0xFF, (man >> 8) & 0xFF])
    return struct.unpack("<f", out)[0]


def fmt_time(v: float) -> str:
    n = int(round(v))
    s = str(n).zfill(6)
    return f"{s[0:2]}:{s[2:4]}:{s[4:6]}"


def fmt_date(v: float) -> str:
    n = int(round(v))
    s = str(n)
    if len(s) == 7 and s[0].isdigit():
        c = int(s[0])
        yy = int(s[1:3])
        mm = s[3:5]
        dd = s[5:7]
        year = 1900 + (c * 100) + yy
        return f"{year:04d}-{mm}-{dd}"
    return s


def fmt_daily_date(v: float) -> str:
    n = int(round(v))
    s = str(n).zfill(7)
    c = int(s[0])
    yy = int(s[1:3])
    mm = s[3:5]
    dd = s[5:7]
    year = 1900 + (c * 100) + yy
    return f"{year:04d}-{mm}-{dd}"


def date_to_time_key(date_str: str, time_str: str, tf: str) -> int:
    if tf == "1d":
        dt = datetime.strptime(f"{date_str} 00:00:00", "%Y-%m-%d %H:%M:%S")
    else:
        dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M:%S")
    dt = dt + timedelta(hours=3)
    return int(dt.timestamp())


def extract_f_number(path_name: str):
    m = re.findall(r"\d+", path_name)
    return int(m[0]) if m else None
