from pathlib import Path
import struct
import re

BASE = Path(r"C:\Users\user\Documents\LiveMetaStock\Daily\Saudi Stock Exchange-Tadawul")
FILE = BASE / "F1.DAT"

data = FILE.read_bytes()

print("=" * 100)
print("FILE:", FILE)
print("SIZE:", len(data))
print("=" * 100)

for rec_size in [28, 32, 36, 40, 44, 48, 56, 64]:
    total = len(data) // rec_size
    if total == 0:
        continue

    print(f"\n--- RECORD SIZE {rec_size} | TOTAL {total} ---")

    for i in range(min(5, total)):
        rec = data[i*rec_size:(i+1)*rec_size]
        hex_part = " ".join(f"{b:02x}" for b in rec[:min(len(rec), 32)])
        print(f"Record #{i+1}")
        print("HEX:", hex_part)

        chunks = [rec[j:j+4] for j in range(0, min(len(rec), 32), 4)]
        vals_le = []
        for c in chunks:
            if len(c) == 4:
                vals_le.append(struct.unpack("<I", c)[0])
        print("UINT32_LE:", vals_le)