import requests
import time
import logging
from datetime import datetime

# ─────────────────────────────────────────────
#  CONFIGURATION — edit these lists as needed
# ─────────────────────────────────────────────

URLS_TO_PING = [
    # Add your API endpoints and website URLs here
    "https://ai-pdf-analyzer-ktoo.onrender.com",
    "https://syneixai.saurabhjha.co.in",
    "https://studymaterial-1heb.onrender.com",
    "https://another-api.com/endpoint",
    "https://blogger-post-j1dx.onrender.com",
    "https://login-backend-61b8.onrender.com",
    "https://leetcosite.onrender.com",
    "https://mithilaartgallery-backend.onrender.com",
    "https://tic-tac-toe-multiplayer.saurabhjha.site",
    "https://keep-alive-my-web-always.onrender.com"
]

PING_INTERVAL_MINUTES = 14          # ping every 14 minutes
REQUEST_TIMEOUT_SECONDS = 30        # max wait per request
RETRY_ATTEMPTS = 3                  # retries on failure
RETRY_DELAY_SECONDS = 5             # wait between retries

# ─────────────────────────────────────────────
#  LOGGING SETUP
# ─────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(),                        # console
        logging.FileHandler("keep_alive.log"),          # log file
    ],
)
log = logging.getLogger(__name__)

# ─────────────────────────────────────────────
#  CORE FUNCTIONS
# ─────────────────────────────────────────────

def ping(url: str) -> bool:
    """Ping a single URL and return True on success."""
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
    """Ping every URL in the list and log a summary."""
    log.info("=" * 60)
    log.info(f"🔔  Ping round started  —  {len(URLS_TO_PING)} URL(s)")
    log.info("=" * 60)

    results = {url: ping(url) for url in URLS_TO_PING}

    passed = sum(results.values())
    failed = len(results) - passed
    log.info(f"📊  Summary: {passed} succeeded, {failed} failed")
    log.info(f"⏰  Next ping in {PING_INTERVAL_MINUTES} minutes\n")


# ─────────────────────────────────────────────
#  MAIN LOOP
# ─────────────────────────────────────────────

if __name__ == "__main__":
    log.info("🚀  Keep-alive pinger started")
    log.info(f"    Interval : every {PING_INTERVAL_MINUTES} minutes")
    log.info(f"    URLs     : {len(URLS_TO_PING)}")
    for u in URLS_TO_PING:
        log.info(f"    • {u}")
    log.info("")

    while True:
        ping_all()
        time.sleep(PING_INTERVAL_MINUTES * 60)
