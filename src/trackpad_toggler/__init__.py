import logging
import os
import subprocess
import time

import dotenv

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

CONNECT_RETRIES = 10
CONNECT_RETRY_DELAY = 2  # seconds between each attempt


def _run_cmd(cmd: list[str]) -> str:
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout.strip()


def main():
    # Look for .env in cwd first, then fall back to the user's home directory,
    # so the CLI works whether run from the project folder or from anywhere else.
    dotenv_path = dotenv.find_dotenv(usecwd=True) or os.path.expanduser(
        "~/.trackpad-toggler.env"
    )
    dotenv.load_dotenv(dotenv_path)

    TRACKPAD_MAC = os.getenv("TRACKPAD_MAC")

    if not TRACKPAD_MAC:
        logger.error(
            "TRACKPAD_MAC environment variable is not set. Please set it in the .env file."
        )
        return

    try:
        is_connected = _run_cmd(["blueutil", "--is-connected", TRACKPAD_MAC])

        if is_connected == "1":
            # Unpair (not just disconnect) so the trackpad fully releases its bond
            # with this Mac and enters advertising mode, ready for the other Mac to claim it.
            logger.info("Trackpad is connected. Unpairing to release it...")
            subprocess.run(["blueutil", "--unpair", TRACKPAD_MAC])
            logger.info("Trackpad unpaired. The other Mac can now connect to it.")
        else:
            # Pair fresh — since the other Mac unpaired it, the trackpad is in
            # advertising mode and needs a new bond before it will accept HID traffic.
            logger.info("Trackpad is free. Pairing and connecting...")
            for attempt in range(1, CONNECT_RETRIES + 1):
                subprocess.run(["blueutil", "--pair", TRACKPAD_MAC])
                time.sleep(CONNECT_RETRY_DELAY)
                if _run_cmd(["blueutil", "--is-connected", TRACKPAD_MAC]) == "1":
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
    except KeyboardInterrupt:
        logger.info("Operation cancelled by user.")
    except Exception as e:
        logger.error(f"An error occurred while toggling the trackpad: {e}")


__all__ = ["main"]
