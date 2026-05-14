import logging
import os

import dotenv

from trackpad_toggler.app import TrackpadTogglerApp

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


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
