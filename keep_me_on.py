

import requests
import time
import logging
import threading
import os
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime

# ─────────────────────────────────────────────
#  CONFIGURATION — edit these lists as needed
# ─────────────────────────────────────────────


URLS_TO_PING = [
    # Add your API endpoints and website URLs here
    "https://ai-pdf-analyzer-ktoo.onrender.com",
    "https://syneixai.saurabhjha.co.in",
    "https://studymaterial-1heb.onrender.com",
    "https://blogger-post-j1dx.onrender.com",
    "https://login-backend-61b8.onrender.com",
    "https://leetcosite.onrender.com",
    "https://mithilaartgallery-backend.onrender.com",
    "https://tic-tac-toe-muldevice.onrender.com",
    "https://keep-alive-my-web-always.onrender.com",
    "https://auto-news-article-posting-agent.onrender.com",
    "https://shiva-marg.onrender.com/api/health"

]



PING_INTERVAL_MINUTES = 14
REQUEST_TIMEOUT_SECONDS = 60        # increased to 60s for slow Render cold starts
RETRY_ATTEMPTS = 3
RETRY_DELAY_SECONDS = 10            # more breathing room between retries

# Render requires a PORT env var to consider the service "Live"
PORT = int(os.environ.get("PORT", 8080))

# ─────────────────────────────────────────────
#  LOGGING SETUP
# ─────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("keep_alive.log"),
    ],
)
log = logging.getLogger(__name__)

last_ping_time = "Not yet"
last_ping_summary = "Not yet"

# ─────────────────────────────────────────────
#  TINY HEALTH-CHECK WEB SERVER
#  This is what makes Render mark the service "Live"
# ─────────────────────────────────────────────

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = f"""
        <h2>✅ Keep-Alive Pinger is Running</h2>
        <p><b>Last ping:</b> {last_ping_time}</p>
        <p><b>Last result:</b> {last_ping_summary}</p>
        <p><b>Interval:</b> Every {PING_INTERVAL_MINUTES} minutes</p>
        <p><b>Watching {len(URLS_TO_PING)} URL(s):</b><br>{"<br>".join(URLS_TO_PING)}</p>
        """.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass  # silence noisy HTTP access logs


def run_server():
    server = HTTPServer(("0.0.0.0", PORT), HealthHandler)
    log.info(f"🌐  Health-check server listening on port {PORT}")
    server.serve_forever()

# ─────────────────────────────────────────────
#  CORE PING FUNCTIONS
# ─────────────────────────────────────────────

def ping(url: str) -> bool:
    for attempt in range(1, RETRY_ATTEMPTS + 1):
        try:
            response = requests.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
            log.info(f"✅  {url}  →  {response.status_code}  ({response.elapsed.total_seconds():.2f}s)")
            return True
        except requests.exceptions.Timeout:
            log.warning(f"⏱️  Timeout  [{attempt}/{RETRY_ATTEMPTS}]  {url}")
        except requests.exceptions.ConnectionError:
            log.warning(f"🔌  Connection error  [{attempt}/{RETRY_ATTEMPTS}]  {url}")
        except requests.exceptions.RequestException as e:
            log.warning(f"⚠️  Request failed  [{attempt}/{RETRY_ATTEMPTS}]  {url}  —  {e}")

        if attempt < RETRY_ATTEMPTS:
            time.sleep(RETRY_DELAY_SECONDS)

    log.error(f"❌  All {RETRY_ATTEMPTS} attempts failed for  {url}")
    return False


def ping_all():
    global last_ping_time, last_ping_summary

    log.info("=" * 60)
    log.info(f"🔔  Ping round started  —  {len(URLS_TO_PING)} URL(s)")
    log.info("=" * 60)

    results = {url: ping(url) for url in URLS_TO_PING}

    passed = sum(results.values())
    failed = len(results) - passed

    last_ping_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    last_ping_summary = f"{passed} succeeded, {failed} failed"

    log.info(f"📊  Summary: {last_ping_summary}")
    log.info(f"⏰  Next ping in {PING_INTERVAL_MINUTES} minutes\n")

# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    log.info("🚀  Keep-alive pinger started")

    # Start health-check web server in background thread
    # Render detects this port → marks service as "Live"
    thread = threading.Thread(target=run_server, daemon=True)
    thread.start()

    # Give the server a moment to bind
    time.sleep(1)

    # Run ping loop forever
    while True:
        ping_all()
        time.sleep(PING_INTERVAL_MINUTES * 60)
