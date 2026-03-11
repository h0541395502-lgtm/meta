from pathlib import Path
from datetime import datetime
import time

WATCH_FOLDER = Path(r"C:\Users\user\Documents\LiveMetaStock\Intraday_1min\Saudi Stock Exchange-Tadawul")
LOG_FILE = Path(r"C:\Users\user\Desktop\metatest\feed_watch_log.txt")
SCAN_EVERY_SECONDS = 10

def now_text():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def log(msg: str):
    line = f"[{now_text()}] {msg}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def snapshot(folder: Path):
    state = {}
    if not folder.exists():
        return state

    for p in folder.iterdir():
        if p.is_file():
            name = p.name.upper()
            if name == "EMASTER" or (name.startswith("F") and name.endswith(".DAT")):
                try:
                    st = p.stat()
                    state[p.name] = (st.st_mtime, st.st_size)
                except Exception:
                    pass
    return state

def main():
    log("=" * 70)
    log(f"Start watching: {WATCH_FOLDER}")
    if not WATCH_FOLDER.exists():
        log("ERROR: watch folder does not exist")
        return

    previous = snapshot(WATCH_FOLDER)
    log(f"Initial files count: {len(previous)}")

    while True:
        try:
            current = snapshot(WATCH_FOLDER)

            added = sorted(set(current) - set(previous))
            removed = sorted(set(previous) - set(current))
            changed = []

            for name in sorted(set(current) & set(previous)):
                if current[name] != previous[name]:
                    changed.append(name)

            if added or removed or changed:
                log("CHANGE DETECTED")
                for name in added:
                    mtime, size = current[name]
                    log(f"  + Added   : {name} | size={size} | mtime={datetime.fromtimestamp(mtime)}")
                for name in changed:
                    mtime, size = current[name]
                    log(f"  * Updated : {name} | size={size} | mtime={datetime.fromtimestamp(mtime)}")
                for name in removed:
                    log(f"  - Removed : {name}")
            else:
                log("No change")

            previous = current
            time.sleep(SCAN_EVERY_SECONDS)

        except KeyboardInterrupt:
            log("Stopped by user")
            break
        except Exception as e:
            log(f"ERROR: {e}")
            time.sleep(SCAN_EVERY_SECONDS)

if __name__ == "__main__":
    main()