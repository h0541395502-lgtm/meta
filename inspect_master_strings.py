from pathlib import Path
import re

files = [
    Path(r"C:\Users\user\Documents\LiveMetaStock\Intraday_1min\Saudi Stock Exchange-Tadawul\MASTER"),
    Path(r"C:\Users\user\Documents\LiveMetaStock\Intraday_1min\Saudi Stock Exchange-Tadawul\EMASTER"),
    Path(r"C:\Users\user\Documents\LiveMetaStock\Daily\Saudi Stock Exchange-Tadawul\MASTER"),
    Path(r"C:\Users\user\Documents\LiveMetaStock\Daily\Saudi Stock Exchange-Tadawul\EMASTER"),
]

for path in files:
    print("=" * 100)
    print("FILE:", path)
    print("EXISTS:", path.exists())
    if not path.exists():
        continue

    data = path.read_bytes()
    print("SIZE:", len(data))

    strings = re.findall(rb"[ -~]{3,}", data)
    seen = set()
    count = 0

    for s in strings:
        text = s.decode("ascii", errors="ignore").strip()
        if text and text not in seen:
            seen.add(text)
            print(text)
            count += 1
            if count >= 150:
                break