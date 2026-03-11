MetaStock Local Viewer - Modular Project

Files:
- app.py              : main entry point
- config.py           : paths and constants
- utils.py            : common helpers, MBF conversion, date/time formatting, encoding cleanup
- index_reader.py     : reading EMASTER / MASTER and symbol/company mappings
- indicators.py       : EMA / RSI / MACD
- bars.py             : reading daily/intraday bars and API data preparation
- templates.py        : mobile-friendly HTML page
- handlers.py         : HTTP routes
- companies.json      : optional fallback for company names if needed

Run:
1) Put all files in one folder.
2) Ensure companies.json is in the same folder if you still want fallback names.
3) Run:
   py app.py
4) Open:
   http://127.0.0.1:8000

Notes:
- Environment remains the same: Python + http.server
- No Flask used
- Arabic names are decoded from EMASTER / MASTER using cp1256 for company names
- Chart mobile layout was improved for phones
