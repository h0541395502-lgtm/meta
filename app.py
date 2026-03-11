from http.server import HTTPServer
from config import BASE_1M, BASE_15M, BASE_DAILY, HOST, PORT
from handlers import Handler
from alerts import start_alert_monitor

if __name__ == "__main__":
    print(f"BASE 1M = {BASE_1M}")
    print(f"BASE 15M = {BASE_15M}")
    print(f"BASE DAILY = {BASE_DAILY}")
    print("Alert monitor started")
    print(f"Server running on http://{HOST}:{PORT}")
    start_alert_monitor()
    HTTPServer((HOST, PORT), Handler).serve_forever()
