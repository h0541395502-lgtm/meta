from pathlib import Path
import re

base = Path(r"C:\Users\user\Desktop\metatest")
files = ["broker.master", "broker.watch", "broker.workspace"]

for name in files:
    path = base / name
    print("=" * 80)
    print("FILE:", name)
    print("EXISTS:", path.exists())

    if not path.exists():
        continue

    data = path.read_bytes()
    print("SIZE:", len(data))

    strings = re.findall(rb"[ -~]{3,}", data)
    shown = set()
    count = 0

    print("STRINGS:")
    for s in strings:
        text = s.decode("ascii", errors="ignore").strip()
        if text and text not in shown:
            shown.add(text)
            print(" ", text)
            count += 1
            if count >= 100:
                break