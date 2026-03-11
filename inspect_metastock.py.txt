from pathlib import Path

base = Path(r"C:\Users\user\Desktop\metatest")

for name in ["EMASTER", "F1.DAT"]:
    p = base / name
    print("=" * 70)
    print(f"FILE: {p.name}")
    print(f"EXISTS: {p.exists()}")
    if p.exists():
        print(f"SIZE: {p.stat().st_size} bytes")
        with open(p, "rb") as f:
            data = f.read(256)
        print("FIRST 256 BYTES (HEX):")
        print(data.hex(" "))
        print("\nFIRST 64 BYTES (RAW):")
        print(data[:64])