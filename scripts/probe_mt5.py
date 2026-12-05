"""Read-only command-line health probe for the local MT5 terminal.

Responsibility: report MT5 terminal connectivity; never place or modify trade orders.
Version: v1.00
Python: 3.13.17+
"""
from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from core import __version__
from core.errors import ApplicationError
from mt5.connection.client import MT5Client


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Probe the local MetaTrader 5 terminal")
    parser.add_argument("--terminal-path", help="Optional path to terminal64.exe")
    args = parser.parse_args(argv)
    client = MT5Client(terminal_path=args.terminal_path)
    exit_code = 0
    try:
        client.connect()
        info = client.call("terminal_info")
        terminal_name = getattr(info, "name", "unknown")
        terminal_build = getattr(info, "build", "unknown")
        print(
            f"MT5 connected | project=v{__version__} | "
            f"terminal={terminal_name!s} | build={terminal_build!s}"
        )
    except ApplicationError as exc:
        print(f"MT5 unavailable: {exc}", file=sys.stderr)
        exit_code = 2
    finally:
        try:
            client.close()
        except ApplicationError as exc:
            print(f"MT5 shutdown error: {exc}", file=sys.stderr)
            exit_code = 2
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
