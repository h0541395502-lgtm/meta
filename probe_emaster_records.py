from pathlib import Path
import re

file_path = Path(r"C:\Users\user\Desktop\metatest\EMASTER")
data = file_path.read_bytes()

candidate_sizes = [48, 53, 64, 80, 96, 128, 192]

print("=" * 100)
print("FILE:", file_path)
print("SIZE:", len(data))
print("=" * 100)

def printable_chunks(block: bytes):
    found = re.findall(rb"[ -~]{2,}", block)
    return [x.decode("ascii", errors="ignore").strip() for x in found if x.strip()]

for rec_size in candidate_sizes:
    if len(data) % rec_size != 0:
        continue

    total = len(data) // rec_size
    print(f"\n{'-'*100}")
    print(f"RECORD SIZE CANDIDATE: {rec_size} | TOTAL RECORDS: {total}")
    print(f"{'-'*100}")

    for i in range(min(20, total)):
        block = data[i*rec_size:(i+1)*rec_size]
        texts = printable_chunks(block)
        if texts:
            print(f"#{i+1:03d}: {texts}")
        else:
            print(f"#{i+1:03d}: []")