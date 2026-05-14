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
            logger.info("Trackpad is connected. Disconnecting...")
            subprocess.run(["blueutil", "--disconnect", TRACKPAD_MAC])
            logger.info("Trackpad disconnected successfully.")
        else:
            logger.info("Trackpad is disconnected. Attempting connection...")
            for attempt in range(1, CONNECT_RETRIES + 1):
                subprocess.run(["blueutil", "--connect", TRACKPAD_MAC])
                time.sleep(CONNECT_RETRY_DELAY)
                if _run_cmd(["blueutil", "--is-connected", TRACKPAD_MAC]) == "1":
                    logger.info("Trackpad connected successfully.")
                    return
                logger.info(
                    f"Not connected yet, retrying... ({attempt}/{CONNECT_RETRIES})"
                )
            logger.error(
                "Failed to connect after several attempts. "
                "Make sure the other Mac has disconnected the trackpad first, "
                "or try touching the trackpad surface to wake it from sleep."
            )
    except Exception as e:
        logger.error(f"An error occurred while toggling the trackpad: {e}")


__all__ = ["main"]
