import logging
import os
import subprocess
import threading
import time

import dotenv
import rumps

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

CONNECT_RETRIES = 10
CONNECT_RETRY_DELAY = 2  # seconds between each attempt
STATUS_POLL_INTERVAL = 5  # seconds between automatic status refreshes


def _run_cmd(cmd: list[str]) -> str:
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout.strip()


def _is_connected(trackpad_mac: str) -> bool:
    return _run_cmd(["blueutil", "--is-connected", trackpad_mac]) == "1"


def _toggle_trackpad(trackpad_mac: str) -> None:
    if _is_connected(trackpad_mac):
        # Unpair (not just disconnect) so the trackpad fully releases its bond
        # with this Mac and enters advertising mode, ready for the other Mac to claim it.
        logger.info("Trackpad is connected. Unpairing to release it...")
        subprocess.run(["blueutil", "--unpair", trackpad_mac])
        logger.info("Trackpad unpaired. The other Mac can now connect to it.")
    else:
        # Pair fresh — since the other Mac unpaired it, the trackpad is in
        # advertising mode and needs a new bond before it will accept HID traffic.
        logger.info("Trackpad is free. Pairing and connecting...")
        for attempt in range(1, CONNECT_RETRIES + 1):
            subprocess.run(["blueutil", "--pair", trackpad_mac])
            time.sleep(CONNECT_RETRY_DELAY)
            if _is_connected(trackpad_mac):
                logger.info("Trackpad paired and connected successfully.")
                return
            logger.info(
                f"Not connected yet, retrying... ({attempt}/{CONNECT_RETRIES})"
            )
        logger.error(
            "Failed to connect after several attempts. "
            "The other Mac may not have released the trackpad yet, "
            "or the trackpad is asleep — try touching its surface to wake it."
        )


class TrackpadTogglerApp(rumps.App):
    def __init__(self, trackpad_mac: str):
        super().__init__("Trackpad Toggler", title="🖱️ …")
        self.trackpad_mac = trackpad_mac
        self._toggling = False

        self.status_item = rumps.MenuItem("Checking status…")
        self.toggle_button = rumps.MenuItem("Toggle Trackpad", callback=self._on_toggle)
        self.menu = [self.status_item, None, self.toggle_button]

        self._poll_timer = rumps.Timer(self._refresh_status, STATUS_POLL_INTERVAL)
        self._poll_timer.start()
        # Do an immediate status check on startup
        self._refresh_status(None)

    def _refresh_status(self, _) -> None:
        connected = _is_connected(self.trackpad_mac)
        if connected:
            self.title = "🖱️ ✓"
            self.status_item.title = "Trackpad: Connected"
        else:
            self.title = "🖱️ ✗"
            self.status_item.title = "Trackpad: Disconnected"

    def _on_toggle(self, _) -> None:
        if self._toggling:
            return
        self._toggling = True
        self.toggle_button.title = "Toggling…"
        threading.Thread(target=self._do_toggle, daemon=True).start()

    def _do_toggle(self) -> None:
        try:
            _toggle_trackpad(self.trackpad_mac)
        except Exception as e:
            logger.error(f"An error occurred while toggling the trackpad: {e}")
        finally:
            self._toggling = False
            self.toggle_button.title = "Toggle Trackpad"
            self._refresh_status(None)


def main():
    # Look for .env in cwd first, then fall back to the user's home directory,
    # so the CLI works whether run from the project folder or from anywhere else.
    dotenv_path = dotenv.find_dotenv(usecwd=True) or os.path.expanduser(
        "~/.trackpad-toggler.env"
    )
    dotenv.load_dotenv(dotenv_path)

    trackpad_mac = os.getenv("TRACKPAD_MAC")

    if not trackpad_mac:
        logger.error(
            "TRACKPAD_MAC environment variable is not set. Please set it in the .env file."
        )
        return

    TrackpadTogglerApp(trackpad_mac).run()


__all__ = ["main"]
