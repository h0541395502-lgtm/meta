from pathlib import Path
import re
import struct

BASE = Path(r"C:\Users\user\Documents\LiveMetaStock\Daily\Saudi Stock Exchange-Tadawul")
EMASTER_PATH = BASE / "EMASTER"

RECORD_SIZE_EMASTER = 192
RECORD_SIZE_FDAT = 32

def mbf32_to_float(b: bytes) -> float:
    if len(b) != 4:
        return 0.0
    if b == b"\x00\x00\x00\x00":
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

def fmt_date(v: float) -> str:
    n = int(round(v))
    s = str(n)
    if len(s) == 7 and s.startswith("1"):
        yy = int(s[1:3])
        mm = s[3:5]
        dd = s[5:7]
        return f"20{yy:02d}-{mm}-{dd}"
    return s

def extract_texts(block: bytes):
    found = re.findall(rb"[ -~]{2,}", block)
    return [x.decode("ascii", errors="ignore").strip() for x in found if x.strip()]

def get_symbol_for_f_number(f_number: int):
    data = EMASTER_PATH.read_bytes()
    rec_index = f_number + 1
    start = (rec_index - 1) * RECORD_SIZE_EMASTER
    end = start + RECORD_SIZE_EMASTER
    block = data[start:end]
    texts = extract_texts(block)

    for t in reversed(texts):
        if re.fullmatch(r"[A-Z]{3,10}", t) or re.fullmatch(r"\d{4}", t):
            return t
    return None

def read_last_bar(file_path: Path):
    data = file_path.read_bytes()
    total_records = len(data) // RECORD_SIZE_FDAT
    if total_records <= 1:
        return None

    last_rec = data[(total_records - 1) * RECORD_SIZE_FDAT: total_records * RECORD_SIZE_FDAT]
    chunks = [last_rec[j:j+4] for j in range(0, 32, 4)]
    vals = [mbf32_to_float(c) for c in chunks]

    return {
        "date": fmt_date(vals[0]),
        "raw_time": vals[1],
        "open": vals[2],
        "high": vals[3],
        "low": vals[4],
        "close": vals[5],
        "volume": int(round(vals[6])),
    }

files = sorted(
    [p for p in BASE.glob("F*.DAT") if re.fullmatch(r"F\d+\.DAT", p.name, re.IGNORECASE)],
    key=lambda p: int(re.findall(r"\d+", p.stem)[0])
)

print("=" * 120)
print("FOUND:", len(files))
print("=" * 120)

for f in files[:20]:
    try:
        f_number = int(re.findall(r"\d+", f.stem)[0])
        symbol = get_symbol_for_f_number(f_number)
        bar = read_last_bar(f)
        if not bar:
            print(f"{f.name:10} | {symbol or '-':8} | no data")
            continue

        print(
            f"{f.name:10} | {str(symbol):8} | "
            f"DATE={bar['date']} | RAW_TIME={bar['raw_time']} | "
            f"O={bar['open']:.2f} H={bar['high']:.2f} "
            f"L={bar['low']:.2f} C={bar['close']:.2f} | "
            f"V={bar['volume']}"
        )
    except Exception as e:
        print(f"{f.name:10} | ERROR: {e}")