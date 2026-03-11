
import time
from alerts import send_telegram_message
from bars import load_bars

def build_summary(symbols):
    lines = []
    for s in symbols:
        try:
            bars = load_bars(s, "1d", 2)
            last = bars[-1]
            prev = bars[-2]
            price = last["close"]
            change = ((price - prev["close"]) / prev["close"]) * 100
            lines.append(f"{s}  {price:.2f}  {change:+.2f}%")
        except:
            pass
    return "\n".join(lines)

def send_watchlist_summary(name, symbols):
    text = f"ملخص قائمة {name}\n\n"
    text += build_summary(symbols)
    send_telegram_message(text)
