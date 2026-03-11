import subprocess
import time
from datetime import datetime

CPU_THRESHOLD = 80.0        # الحد الأعلى
CHECK_INTERVAL = 10         # كل كم ثانية يفحص
MAX_CONSECUTIVE_HITS = 5    # عدد مرات التجاوز المتتالية قبل الإيقاف

LOG_FILE = r"C:\Users\user\Desktop\metatest\cpu_guard_log.txt"


def log(msg):
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def get_python_cpu_usage():
    """
    يستخدم PowerShell لجمع استهلاك CPU الحالي لكل عمليات python.exe
    """
    cmd = [
        "powershell",
        "-NoProfile",
        "-Command",
        r"""
        $procs = Get-Process python -ErrorAction SilentlyContinue
        if (!$procs) { Write-Output "0"; exit }
        $total = ($procs | Measure-Object -Property CPU -Sum).Sum
        Start-Sleep -Milliseconds 800
        $procs2 = Get-Process python -ErrorAction SilentlyContinue
        if (!$procs2) { Write-Output "0"; exit }
        $total2 = ($procs2 | Measure-Object -Property CPU -Sum).Sum
        $cpu = (($total2 - $total) / 0.8) / $env:NUMBER_OF_PROCESSORS * 100
        if ($cpu -lt 0) { $cpu = 0 }
        [math]::Round($cpu, 2)
        """
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return float(result.stdout.strip())
    except Exception:
        return 0.0


def kill_python_processes():
    subprocess.run(
        ["taskkill", "/F", "/IM", "python.exe"],
        capture_output=True,
        text=True
    )


def main():
    hits = 0
    log("CPU guard started")

    while True:
        try:
            cpu = get_python_cpu_usage()
            log(f"Current python CPU = {cpu}%")

            if cpu >= CPU_THRESHOLD:
                hits += 1
                log(f"High CPU hit {hits}/{MAX_CONSECUTIVE_HITS}")
            else:
                if hits > 0:
                    log("CPU back to normal, counter reset")
                hits = 0

            if hits >= MAX_CONSECUTIVE_HITS:
                log("CPU threshold exceeded repeatedly. Killing python processes.")
                kill_python_processes()
                log("Python processes terminated.")
                break

        except Exception as e:
            log(f"ERROR: {e}")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()