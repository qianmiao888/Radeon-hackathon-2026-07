"""SafeRemix Studio application entry point."""

from __future__ import annotations

import argparse
import os

from saferemix.config import DEFAULT_HOST, DEFAULT_PORT
from saferemix.logging_utils import configure_logging
from saferemix.ui import build_app


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run SafeRemix Studio locally.")
    parser.add_argument(
        "--host", default=os.getenv("SAFEREMIX_HOST", DEFAULT_HOST), help="Bind host."
    )
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.getenv("SAFEREMIX_PORT", str(DEFAULT_PORT))),
        help="Bind port.",
    )
    return parser.parse_args()


def main() -> None:
    configure_logging()
    args = parse_args()
    app = build_app()
    app.launch(
        server_name=args.host,
        server_port=args.port,
        share=False,
        inbrowser=False,
        show_error=False,
    )


if __name__ == "__main__":
    main()
