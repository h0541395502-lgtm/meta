import re
from config import RECORD_SIZE_FDAT, DAILY_RECORD_SIZE, MAX_TABLE_ROWS
from utils import mbf32_to_float, fmt_date, fmt_time, fmt_daily_date, date_to_time_key
from index_reader import get_base_for_tf, load_index_records, get_symbol_for_f_number, get_company_name_for_symbol, get_file_for_symbol
from indicators import add_indicators_to_bars


def parse_daily_bars(file_path):
    data = file_path.read_bytes()
    total_records = len(data) // DAILY_RECORD_SIZE
    if total_records <= 1:
        return []
    bars = []
    for i in range(1, total_records):
        rec = data[i * DAILY_RECORD_SIZE:(i + 1) * DAILY_RECORD_SIZE]
        chunks = [rec[j:j + 4] for j in range(0, DAILY_RECORD_SIZE, 4)]
        vals = [mbf32_to_float(c) for c in chunks]
        try:
            date_str = fmt_daily_date(vals[0])
            time_key = date_to_time_key(date_str, "00:00:00", "1d")
        except Exception:
            continue
        bars.append({
            "date": date_str,
            "time": "00:00:00",
            "time_key": time_key,
            "open": vals[1],
            "high": vals[2],
            "low": vals[3],
            "close": vals[4],
            "volume": int(round(vals[5])),
        })
    return bars


def read_last_bar_daily(file_path):
    bars = parse_daily_bars(file_path)
    return bars[-1] if bars else None


def parse_all_bars(file_path, tf):
    if tf == "1d":
        return parse_daily_bars(file_path)
    data = file_path.read_bytes()
    total_records = len(data) // RECORD_SIZE_FDAT
    if total_records <= 1:
        return []
    bars = []
    for i in range(1, total_records):
        rec = data[i * RECORD_SIZE_FDAT:(i + 1) * RECORD_SIZE_FDAT]
        chunks = [rec[j:j + 4] for j in range(0, 32, 4)]
        vals = [mbf32_to_float(c) for c in chunks]
        date_str = fmt_date(vals[0])
        time_str = fmt_time(vals[1])
        try:
            time_key = date_to_time_key(date_str, time_str, tf)
        except Exception:
            continue
        bars.append({
            "date": date_str,
            "time": time_str,
            "time_key": time_key,
            "open": vals[2],
            "high": vals[3],
            "low": vals[4],
            "close": vals[5],
            "volume": int(round(vals[6])),
        })
    return bars


def read_last_bar_fast(file_path, tf):
    if tf == "1d":
        return read_last_bar_daily(file_path)
    data = file_path.read_bytes()
    total_records = len(data) // RECORD_SIZE_FDAT
    if total_records <= 1:
        return None
    last_rec = data[(total_records - 1) * RECORD_SIZE_FDAT: total_records * RECORD_SIZE_FDAT]
    chunks = [last_rec[j:j + 4] for j in range(0, 32, 4)]
    vals = [mbf32_to_float(c) for c in chunks]
    return {
        "date": fmt_date(vals[0]),
        "time": fmt_time(vals[1]),
        "open": vals[2],
        "high": vals[3],
        "low": vals[4],
        "close": vals[5],
        "volume": int(round(vals[6])),
    }


def load_market_data(tf):
    base = get_base_for_tf(tf)
    if not base.exists():
        return {"error": f"المجلد غير موجود:\n{base}"}
    files = sorted(
        [p for p in base.glob("F*.DAT") if re.fullmatch(r"F\d+\.DAT", p.name, re.IGNORECASE)],
        key=lambda p: int(re.findall(r"\d+", p.stem)[0])
    )
    if not files:
        return {"error": f"لم يتم العثور على ملفات F*.DAT داخل:\n{base}"}
    idx = load_index_records(tf)
    if not idx["records"]:
        return {"error": f"تعذر قراءة أسماء الشركات والرموز من EMASTER / MASTER داخل:\n{base}"}

    rows = []
    for f in files[:MAX_TABLE_ROWS]:
        try:
            f_number = int(re.findall(r"\d+", f.stem)[0])
            symbol = get_symbol_for_f_number(f_number, tf)
            last_bar = read_last_bar_fast(f, tf)
            if not last_bar:
                continue
            rows.append({
                "file": f.name,
                "symbol": symbol,
                "company_name": get_company_name_for_symbol(symbol, tf) if symbol else "",
                **last_bar,
            })
        except Exception:
            pass
    return {"rows": rows, "count": len(rows), "base": str(base), "tf": tf, "index_source": idx["source"]}


def load_symbol_bars(symbol, limit, tf):
    if not symbol:
        return {"error": "لم يتم إرسال رمز السهم"}
    file_path = get_file_for_symbol(symbol, tf)
    if not file_path:
        return {"error": f"لم يتم العثور على ملف للسهم {symbol} على فاصل {tf}"}
    bars = parse_all_bars(file_path, tf)
    if limit > 0:
        bars = bars[-limit:]
    bars, indicators = add_indicators_to_bars(bars)
    return {
        "symbol": symbol,
        "company_name": get_company_name_for_symbol(symbol, tf),
        "file": file_path.name,
        "tf": tf,
        "bars": bars,
        "indicators": indicators,
    }
