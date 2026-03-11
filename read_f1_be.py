from pathlib import Path
import struct

file_path = Path(r"C:\Users\user\Desktop\metatest\F1.DAT")
data = file_path.read_bytes()

record_size = 32
total_records = len(data) // record_size

print("=" * 80)
print("FILE:", file_path)
print("SIZE:", len(data))
print("RECORD SIZE:", record_size)
print("TOTAL RECORDS:", total_records)
print("=" * 80)

for i in range(1, min(10, total_records)):  # نتجاوز أول سجل لأنه header
    rec = data[i * record_size:(i + 1) * record_size]

    chunks = [rec[j:j+4] for j in range(0, 32, 4)]
    ints_be = [struct.unpack(">I", c)[0] for c in chunks]
    floats_be = [struct.unpack(">f", c)[0] for c in chunks]

    print(f"\nRecord #{i+1}")
    print("HEX   :", rec.hex(" "))
    print("UINT32_BE:", ints_be)
    print("FLOAT_BE :", [round(x, 6) for x in floats_be])