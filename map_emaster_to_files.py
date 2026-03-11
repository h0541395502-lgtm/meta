from pathlib import Path
import re
import struct

base = Path(r"C:\Users\user\Desktop\metatest")
emaster_path = base / "EMASTER"

RECORD_SIZE = 192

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

def fmt_time(v: float) -> str:
    n = int(round(v))
    s = str(n).zfill(6)
    return f"{s[0:2]}:{s[2:4]}:{s[4:6]}"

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
    data = emaster_path.read_bytes()
    rec_index = f_number + 1   # فرضيتنا الحالية: F1 -> record 2
    start = (rec_index - 1) * RECORD_SIZE
    end = start + RECORD_SIZE
    block = data[start:end]
    texts = extract_texts(block)

    candidates = []
    for t in texts:
        if re.fullmatch(r"[A-Z]{3,10}", t):
            candidates.append(t)
        elif re.fullmatch(r"\d{4}", t):
            candidates.append(t)

    if candidates:
        return candidates[-1], texts
    return None, texts

def read_last_bar(file_path: Path):
    data = file_path.read_bytes()
    record_size = 32
    total_records = len(data) // record_size
    if total_records <= 1:
        return None

    last_rec = data[(total_records - 1) * record_size: total_records * record_size]
    chunks = [last_rec[j:j+4] for j in range(0, 32, 4)]
    vals = [mbf32_to_float(c) for c in chunks]

    return {
        "bars": total_records - 1,
        "date": fmt_date(vals[0]),
        "time": fmt_time(vals[1]),
        "open": vals[2],
        "high": vals[3],
        "low": vals[4],
        "close": vals[5],
        "volume": int(round(vals[6])),
    }

files = sorted(
    [p for p in base.glob("F*.DAT") if re.fullmatch(r"F\d+\.DAT", p.name, re.IGNORECASE)],
    key=lambda p: int(re.findall(r"\d+", p.stem)[0])
)

print("=" * 120)
print("FILENAME    SYMBOL    DATE         TIME      CLOSE     VOLUME    RAW_TEXTS")
print("=" * 120)

for f in files:
    f_number = int(re.findall(r"\d+", f.stem)[0])
    symbol, texts = get_symbol_for_f_number(f_number)
    bar = read_last_bar(f)

    close = f"{bar['close']:.2f}" if bar else "-"
    volume = str(bar["volume"]) if bar else "-"
    date = bar["date"] if bar else "-"
    time = bar["time"] if bar else "-"

    print(f"{f.name:10}  {str(symbol):8}  {date:10}  {time:8}  {close:8}  {volume:8}  {texts}")