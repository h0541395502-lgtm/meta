from pathlib import Path

BASE_1M = Path(r"C:\Users\user\Documents\LiveMetaStock\Intraday_1min\Saudi Stock Exchange-Tadawul")
BASE_15M = Path(r"C:\Users\user\Documents\LiveMetaStock\Intraday_15min\Saudi Stock Exchange-Tadawul")
BASE_DAILY = Path(r"C:\Users\user\Documents\LiveMetaStock\Daily\Saudi Stock Exchange-Tadawul")
COMPANIES_PATH = Path(__file__).with_name("companies.json")

RECORD_SIZE_EMASTER = 192
RECORD_SIZE_MASTER = 53
RECORD_SIZE_FDAT = 32
DAILY_RECORD_SIZE = 28
MAX_BARS_DEFAULT = 500
MAX_TABLE_ROWS = 2000
HOST = "0.0.0.0"
PORT = 8000


# --- Telegram Bot Settings ---
TELEGRAM_ENABLED = True
TELEGRAM_BOT_TOKEN = "8662548948:AAGI8OiOraPVi-n4z3vX_zJ2IDAUoX2LqIY"
TELEGRAM_CHAT_ID = "8554362051"
