import logging
import threading

import rumps

from trackpad_toggler.bluetooth import is_connected, toggle_trackpad

logger = logging.getLogger(__name__)

STATUS_POLL_INTERVAL = 5  # seconds between automatic status refreshes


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
        connected = is_connected(self.trackpad_mac)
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
            toggle_trackpad(self.trackpad_mac)
        except Exception as e:
            logger.error(f"An error occurred while toggling the trackpad: {e}")
        finally:
            self._toggling = False
            self.toggle_button.title = "Toggle Trackpad"
            self._refresh_status(None)
