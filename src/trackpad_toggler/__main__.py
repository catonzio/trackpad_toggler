import subprocess
import dotenv
import os
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

dotenv.load_dotenv()  # Load environment variables from .env file

# Replace with your actual Magic Trackpad MAC address
TRACKPAD_MAC = os.getenv("TRACKPAD_MAC", "00:00:00:00:00:00")


def run_cmd(cmd: list[str]) -> str:
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout.strip()


def toggle_trackpad():
    try:
        # Check current connection state (returns 1 for connected, 0 for disconnected)
        is_connected = run_cmd(["blueutil", "--is-connected", TRACKPAD_MAC])

        if is_connected == "1":
            logger.info("Trackpad is connected. Disconnecting...")
            # Unpair/Disconnect to free it up for the other Mac
            subprocess.run(["blueutil", "--disconnect", TRACKPAD_MAC])
            logger.info("Trackpad disconnected successfully.")
        else:
            logger.info("Trackpad is disconnected. Attempting connection...")
            # Force a connection attempt
            subprocess.run(["blueutil", "--connect", TRACKPAD_MAC])
            logger.info("Trackpad connection sequence sent.")
    except Exception as e:
        logger.error(f"An error occurred while toggling the trackpad: {e}")


if __name__ == "__main__":
    toggle_trackpad()
