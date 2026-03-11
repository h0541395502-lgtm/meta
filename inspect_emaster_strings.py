from pathlib import Path
import re

file_path = Path(r"C:\Users\user\Desktop\metatest\EMASTER")
data = file_path.read_bytes()

print("=" * 80)
print("FILE:", file_path)
print("SIZE:", len(data))
print("=" * 80)

# استخراج المقاطع النصية القابلة للقراءة
ascii_strings = re.findall(rb"[ -~]{3,}", data)

seen = set()
count = 0

for s in ascii_strings:
    text = s.decode("ascii", errors="ignore").strip()
    if text and text not in seen:
        seen.add(text)
        print(text)
        count += 1
        if count >= 200:
            break