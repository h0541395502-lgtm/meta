from pathlib import Path
import struct
import re

base = Path(r"C:\Users\user\Desktop\metatest")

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

print("=" * 110)
print(f"FOUND FILES: {len(files)}")
print("=" * 110)

for f in files:
    try:
        bar = read_last_bar(f)
        if not bar:
            print(f"{f.name:10} | no data")
            continue

        print(
            f"{f.name:10} | bars={bar['bars']:6} | "
            f"{bar['date']} {bar['time']} | "
            f"O={bar['open']:.2f} H={bar['high']:.2f} "
            f"L={bar['low']:.2f} C={bar['close']:.2f} | "
            f"V={bar['volume']}"
        )
    except Exception as e:
        print(f"{f.name:10} | ERROR: {e}")