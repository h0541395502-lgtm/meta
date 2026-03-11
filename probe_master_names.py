from pprint import pprint

INTRADAY_1M_DIR = r"C:\Users\user\Documents\LiveMetaStock\Intraday_1min\Saudi Stock Exchange-Tadawul"

names = load_company_names_from_index(INTRADAY_1M_DIR)

print("count =", len(names))
for i, (sym, name) in enumerate(names.items()):
    if sym.startswith("__F"):
        continue
    print(sym, "=>", name)
    if i > 50:
        break