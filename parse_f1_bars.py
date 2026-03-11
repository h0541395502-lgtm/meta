from pathlib import Path
import struct

file_path = Path(r"C:\Users\user\Desktop\metatest\F1.DAT")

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
    return s

data = file_path.read_bytes()
record_size = 32
total_records = len(data) // record_size

bars = []

# نتجاوز أول سجل لأنه header
for i in range(1, total_records):
    rec = data[i * record_size:(i + 1) * record_size]
    chunks = [rec[j:j+4] for j in range(0, 32, 4)]
    vals = [mbf32_to_float(c) for c in chunks]

    if len(vals) != 8:
        continue

    bar = {
        "raw_date": vals[0],
        "raw_time": vals[1],
        "open": vals[2],
        "high": vals[3],
        "low": vals[4],
        "close": vals[5],
        "volume": vals[6],
        "extra": vals[7],
    }
    bars.append(bar)

print("=" * 100)
print(f"TOTAL BARS: {len(bars)}")
print("=" * 100)

for bar in bars[-20:]:
    print(
        f"DATE={fmt_date(bar['raw_date'])} | "
        f"TIME={fmt_time(bar['raw_time'])} | "
        f"O={bar['open']:.2f} H={bar['high']:.2f} "
        f"L={bar['low']:.2f} C={bar['close']:.2f} | "
        f"V={int(round(bar['volume']))}"
    )