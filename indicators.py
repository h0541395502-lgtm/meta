def ema(values, period):
    out = [None] * len(values)
    if len(values) < period:
        return out
    alpha = 2 / (period + 1)
    sma = sum(values[:period]) / period
    out[period - 1] = sma
    prev = sma
    for i in range(period, len(values)):
        prev = (values[i] * alpha) + (prev * (1 - alpha))
        out[i] = prev
    return out


def rsi(values, period=14):
    out = [None] * len(values)
    if len(values) <= period:
        return out
    gains, losses = [], []
    for i in range(1, period + 1):
        change = values[i] - values[i - 1]
        gains.append(max(change, 0))
        losses.append(abs(min(change, 0)))
    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period
    out[period] = 100.0 if avg_loss == 0 else 100 - (100 / (1 + (avg_gain / avg_loss)))
    for i in range(period + 1, len(values)):
        change = values[i] - values[i - 1]
        gain = max(change, 0)
        loss = abs(min(change, 0))
        avg_gain = ((avg_gain * (period - 1)) + gain) / period
        avg_loss = ((avg_loss * (period - 1)) + loss) / period
        out[i] = 100.0 if avg_loss == 0 else 100 - (100 / (1 + (avg_gain / avg_loss)))
    return out


def macd(values, fast=12, slow=26, signal=9):
    ema_fast = ema(values, fast)
    ema_slow = ema(values, slow)
    macd_line = [None] * len(values)
    for i in range(len(values)):
        if ema_fast[i] is not None and ema_slow[i] is not None:
            macd_line[i] = ema_fast[i] - ema_slow[i]
    macd_clean = [x if x is not None else 0 for x in macd_line]
    signal_line = ema(macd_clean, signal)
    hist = [None] * len(values)
    for i in range(len(values)):
        if macd_line[i] is not None and signal_line[i] is not None:
            hist[i] = macd_line[i] - signal_line[i]
    return macd_line, signal_line, hist


def add_indicators_to_bars(bars):
    if not bars:
        return bars, {}
    closes = [b["close"] for b in bars]
    ema20 = ema(closes, 20)
    ema50 = ema(closes, 50)
    rsi14 = rsi(closes, 14)
    macd_line, signal_line, hist = macd(closes, 12, 26, 9)
    for i, b in enumerate(bars):
        b["ema20"] = round(ema20[i], 4) if ema20[i] is not None else None
        b["ema50"] = round(ema50[i], 4) if ema50[i] is not None else None
        b["rsi14"] = round(rsi14[i], 4) if rsi14[i] is not None else None
        b["macd"] = round(macd_line[i], 4) if macd_line[i] is not None else None
        b["macd_signal"] = round(signal_line[i], 4) if signal_line[i] is not None else None
        b["macd_hist"] = round(hist[i], 4) if hist[i] is not None else None
    last = bars[-1]
    return bars, {
        "last_rsi14": last["rsi14"],
        "last_macd": last["macd"],
        "last_macd_signal": last["macd_signal"],
        "last_macd_hist": last["macd_hist"],
    }
