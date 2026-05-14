import subprocess
import dotenv
import os
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def _run_cmd(cmd: list[str]) -> str:
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout.strip()


def main():
    # Look for .env in cwd first, then fall back to the user's home directory,
    # so the CLI works whether run from the project folder or from anywhere else.
    dotenv_path = dotenv.find_dotenv(usecwd=True) or os.path.expanduser("~/.trackpad-toggler.env")
    dotenv.load_dotenv(dotenv_path)

    TRACKPAD_MAC = os.getenv("TRACKPAD_MAC")

    if not TRACKPAD_MAC:
        logger.error("TRACKPAD_MAC environment variable is not set. Please set it in the .env file.")
        return
    
    try:
        is_connected = _run_cmd(["blueutil", "--is-connected", TRACKPAD_MAC])

        if is_connected == "1":
            logger.info("Trackpad is connected. Disconnecting...")
            subprocess.run(["blueutil", "--disconnect", TRACKPAD_MAC])
            logger.info("Trackpad disconnected successfully.")
        else:
            logger.info("Trackpad is disconnected. Attempting connection...")
            subprocess.run(["blueutil", "--connect", TRACKPAD_MAC])
            logger.info("Trackpad connection sequence sent.")
    except Exception as e:
        logger.error(f"An error occurred while toggling the trackpad: {e}")


__all__ = ["main"]