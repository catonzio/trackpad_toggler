import argparse
import logging
import os
import sys

import dotenv

from trackpad_toggler.bluetooth import connect_trackpad, disconnect_trackpad, toggle_trackpad

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def _load_trackpad_mac() -> str | None:
    # Look for .env in cwd first, then fall back to the user's home directory,
    # so the CLI works whether run from the project folder or from anywhere else.
    dotenv_path = dotenv.find_dotenv(usecwd=True) or os.path.expanduser(
        "~/.trackpad-toggler.env"
    )
    dotenv.load_dotenv(dotenv_path)
    return os.getenv("TRACKPAD_MAC")


def main():
    parser = argparse.ArgumentParser(
        prog="trackpad-toggler",
        description="Toggle, connect, or disconnect a Bluetooth trackpad.",
    )
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("connect", help="Pair and connect the trackpad.")
    subparsers.add_parser("disconnect", help="Unpair the trackpad so another Mac can claim it.")
    subparsers.add_parser("toggle", help="Connect if disconnected, disconnect if connected.")

    args = parser.parse_args()

    trackpad_mac = _load_trackpad_mac()
    if not trackpad_mac:
        logger.error(
            "TRACKPAD_MAC environment variable is not set. Please set it in the .env file."
        )
        sys.exit(1)

    if args.command == "connect":
        connect_trackpad(trackpad_mac)
    elif args.command == "disconnect":
        disconnect_trackpad(trackpad_mac)
    elif args.command == "toggle":
        toggle_trackpad(trackpad_mac)
    else:
        # No subcommand — launch the menu bar app.
        from trackpad_toggler.app import TrackpadTogglerApp
        TrackpadTogglerApp(trackpad_mac).run()


__all__ = ["main"]
