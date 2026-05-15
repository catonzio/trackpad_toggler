import logging
import subprocess
import time

logger = logging.getLogger(__name__)

CONNECT_RETRIES = 10
CONNECT_RETRY_DELAY = 2  # seconds between each attempt


def _run_cmd(cmd: list[str]) -> str:
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout.strip()


def is_connected(trackpad_mac: str) -> bool:
    return _run_cmd(["blueutil", "--is-connected", trackpad_mac]) == "1"


def connect_trackpad(trackpad_mac: str) -> None:
    # Pair fresh — since the other Mac unpaired it, the trackpad is in
    # advertising mode and needs a new bond before it will accept HID traffic.
    logger.info("Trackpad is free. Pairing and connecting...")
    for attempt in range(1, CONNECT_RETRIES + 1):
        subprocess.run(["blueutil", "--pair", trackpad_mac])
        time.sleep(CONNECT_RETRY_DELAY)
        if is_connected(trackpad_mac):
            logger.info("Trackpad paired and connected successfully.")
            return
        logger.info(f"Not connected yet, retrying... ({attempt}/{CONNECT_RETRIES})")
    logger.error(
        "Failed to connect after several attempts. "
        "The other Mac may not have released the trackpad yet, "
        "or the trackpad is asleep — try touching its surface to wake it."
    )


def disconnect_trackpad(trackpad_mac: str) -> None:
    # Unpair (not just disconnect) so the trackpad fully releases its bond
    # with this Mac and enters advertising mode, ready for the other Mac to claim it.
    logger.info("Trackpad is connected. Unpairing to release it...")
    subprocess.run(["blueutil", "--unpair", trackpad_mac])
    logger.info("Trackpad unpaired. The other Mac can now connect to it.")


def toggle_trackpad(trackpad_mac: str) -> None:
    if is_connected(trackpad_mac):
        disconnect_trackpad(trackpad_mac)
    else:
        connect_trackpad(trackpad_mac)
