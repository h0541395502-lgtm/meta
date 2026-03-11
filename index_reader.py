from pathlib import Path
from config import BASE_1M, BASE_15M, BASE_DAILY, RECORD_SIZE_EMASTER, RECORD_SIZE_MASTER
from utils import normalize_symbol, clean_symbol_field, clean_name_field, load_company_names

INDEX_CACHE = {}


def get_base_for_tf(tf: str) -> Path:
    if tf == "15m":
        return BASE_15M
    if tf == "1d":
        return BASE_DAILY
    return BASE_1M


def get_emaster_path_for_tf(tf: str) -> Path:
    return get_base_for_tf(tf) / "EMASTER"


def get_master_path_for_tf(tf: str) -> Path:
    return get_base_for_tf(tf) / "MASTER"


def parse_emaster_records(path: Path):
    if not path.exists():
        return []
    data = path.read_bytes()
    if len(data) < RECORD_SIZE_EMASTER * 2:
        return []

    records = []
    total = len(data) // RECORD_SIZE_EMASTER
    for i in range(1, total):
        rec = data[i * RECORD_SIZE_EMASTER:(i + 1) * RECORD_SIZE_EMASTER]
        if len(rec) < RECORD_SIZE_EMASTER:
            continue
        file_no = rec[2]
        symbol = normalize_symbol(clean_symbol_field(rec[11:25]))
        company_name = clean_name_field(rec[32:48])
        if not symbol:
            continue
        if not company_name:
            company_name = symbol
        records.append({"file_no": int(file_no), "symbol": symbol, "company_name": company_name})
    return records


def parse_master_records(path: Path):
    if not path.exists():
        return []
    data = path.read_bytes()
    if len(data) < RECORD_SIZE_MASTER * 2:
        return []

    records = []
    total = len(data) // RECORD_SIZE_MASTER
    for i in range(1, total):
        rec = data[i * RECORD_SIZE_MASTER:(i + 1) * RECORD_SIZE_MASTER]
        if len(rec) < RECORD_SIZE_MASTER:
            continue
        file_no = rec[0]
        company_name = clean_name_field(rec[7:23])
        symbol = normalize_symbol(clean_symbol_field(rec[36:50]))
        if not symbol:
            continue
        if not company_name:
            company_name = symbol
        records.append({"file_no": int(file_no), "symbol": symbol, "company_name": company_name})
    return records


def load_index_records(tf: str):
    if tf in INDEX_CACHE:
        return INDEX_CACHE[tf]

    records = parse_emaster_records(get_emaster_path_for_tf(tf))
    source = "EMASTER"
    if not records:
        records = parse_master_records(get_master_path_for_tf(tf))
        source = "MASTER"

    by_file = {}
    by_symbol = {}
    for row in records:
        file_no = row["file_no"]
        symbol = normalize_symbol(row["symbol"])
        company_name = row["company_name"] or symbol
        by_file[file_no] = {"symbol": symbol, "company_name": company_name}
        by_symbol[symbol] = {"file_no": file_no, "company_name": company_name}

    payload = {
        "source": source if records else None,
        "records": records,
        "by_file": by_file,
        "by_symbol": by_symbol,
    }
    INDEX_CACHE[tf] = payload
    return payload


def get_symbol_for_f_number(f_number: int, tf: str):
    row = load_index_records(tf)["by_file"].get(int(f_number))
    return row["symbol"] if row else None


def get_company_name_for_symbol(symbol: str, tf: str):
    symbol = normalize_symbol(symbol)
    row = load_index_records(tf)["by_symbol"].get(symbol)
    if row and row.get("company_name"):
        return row["company_name"]
    return load_company_names().get(symbol, symbol or "")


def get_file_for_symbol(symbol: str, tf: str):
    symbol = normalize_symbol(symbol)
    idx = load_index_records(tf)
    base = get_base_for_tf(tf)

    row = idx["by_symbol"].get(symbol)
    if row:
        f_number = row.get("file_no")
        if f_number is not None:
            candidate = base / f"F{int(f_number)}.DAT"
            if candidate.exists():
                return candidate

    for f in sorted(base.glob("F*.DAT")):
        try:
            f_number = int(''.join(ch for ch in f.stem if ch.isdigit()))
            s = get_symbol_for_f_number(f_number, tf)
            if normalize_symbol(s) == symbol:
                return f
        except Exception:
            pass
    return None
