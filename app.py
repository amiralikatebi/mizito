import os
import requests
import time
import logging
from datetime import datetime
from dotenv import load_dotenv
from fastapi import FastAPI
import threading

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
app = FastAPI()
status = {"running": False, "pings": 0, "started": None}

def ping_loop():
    session = requests.Session()
    status["running"] = True
    status["started"] = datetime.now().isoformat()
    while True:
        try:
            start = time.time()
            r = session.post(URL, json=payload, headers=headers, timeout=TIMEOUT)
            latency = round(time.time() - start, 2)
            if r.status_code == 200:
                log.info(f"ONLINE {latency}s")
            elif r.status_code == 401:
                log.error("TOKEN EXPIRED")
                break
            else:
                log.warning(f"STATUS {r.status_code} {r.text[:120]}")
        except Exception as e:
            log.exception(f"ERROR {e}")
        status["pings"] += 1
        time.sleep(INTERVAL)
    status["running"] = False

@app.on_event("startup")
def startup():
    threading.Thread(target=ping_loop, daemon=True).start()

@app.get("/")
def root():
    return {"service": "mizito-keepalive", **status}