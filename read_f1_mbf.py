from pathlib import Path
import struct

file_path = Path(r"C:\Users\user\Desktop\metatest\F1.DAT")
dop_path = Path(r"C:\Users\user\Desktop\metatest\F1.DOP")

def mbf32_to_float(b: bytes) -> float:
    if len(b) != 4:
        return 0.0

    # بناء على وصف/أمثلة فك MBF المستخدم مع ملفات MetaStock القديمة
    # المصدر الذي راجعته يوضح أن بيانات MetaStock legacy تُخزن بصيغة MBF لا IEEE.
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

data = file_path.read_bytes()
record_size = 32
total_records = len(data) // record_size

print("=" * 80)
print("FILE:", file_path)
print("SIZE:", len(data))
print("RECORD SIZE:", record_size)
print("TOTAL RECORDS:", total_records)
print("F1.DOP EXISTS:", dop_path.exists())
if dop_path.exists():
    print("F1.DOP SIZE:", dop_path.stat().st_size)
print("=" * 80)

# أول سجل غالبًا header
for i in range(1, min(10, total_records)):
    rec = data[i * record_size:(i + 1) * record_size]
    chunks = [rec[j:j+4] for j in range(0, 32, 4)]
    values = [mbf32_to_float(c) for c in chunks]

    print(f"\nRecord #{i+1}")
    print("HEX   :", rec.hex(" "))
    print("MBF   :", [round(v, 6) for v in values])

    # عرض تخميني شائع لسجل 8 حقول
    if len(values) == 8:
        print("GUESS :", {
            "field1": values[0],
            "field2": values[1],
            "field3": values[2],
            "field4": values[3],
            "field5": values[4],
            "field6": values[5],
            "field7": values[6],
            "field8": values[7],
        })