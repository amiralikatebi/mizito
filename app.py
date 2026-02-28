import os
import requests
import time
import logging
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("MIZITO_TOKEN")
URL = "https://app.mizito.ir/api/workspace/userId"
INTERVAL = 150
TIMEOUT = 15
LOG_FILE = "mizito_online.log"

if not TOKEN:
    raise SystemExit("MIZITO_TOKEN not set")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

log = logging.getLogger("MIZITO")

headers = {
    "x-token": TOKEN,
    "Content-Type": "application/json;charset=UTF-8",
    "Origin": "https://office.mizito.ir",
    "Referer": "https://office.mizito.ir/",
    "User-Agent": "Mozilla/5.0"
}

payload = {}

def ping(session):
    try:
        start = time.time()
        r = session.post(URL, json=payload, headers=headers, timeout=TIMEOUT)
        latency = round(time.time() - start, 2)
        if r.status_code == 200:
            log.info(f"ONLINE {latency}s")
            return True
        if r.status_code == 401:
            log.error("TOKEN EXPIRED")
            return False
        log.warning(f"STATUS {r.status_code} {r.text[:120]}")
        return True
    except Exception as e:
        log.exception(f"ERROR {e}")
        return True

def main():
    log.info("START")
    session = requests.Session()
    count = 0
    start_time = datetime.now()
    while True:
        ok = ping(session)
        if not ok:
            log.error("STOP")
            break
        count += 1
        if count % 10 == 0:
            uptime = datetime.now() - start_time
            log.info(f"STATS pings={count} uptime={uptime}")
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()