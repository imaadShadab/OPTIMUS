"""Command line entry point for the verifier and synthetic replay."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys
from typing import Sequence

if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "optimus"

from .demo import render_report, run_demo
from .verification import verify_readback


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify paired aviation readback text.")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="compare a single pre-paired exchange")
    check.add_argument("--controller", required=True, help="controller clearance text")
    check.add_argument("--pilot", required=True, help="pilot readback text")
    demo = commands.add_parser("demo", help="replay the public synthetic fixtures")
    demo.add_argument("--html", type=Path, help="write a standalone HTML report")
    args = parser.parse_args(argv)

    if args.command == "check":
        try:
            result = verify_readback(args.controller, args.pilot)
        except ValueError as error:
            check.error(str(error))
        print(json.dumps(asdict(result), indent=2))
        return 0

    exchanges = run_demo()
    if args.html is not None:
        try:
            args.html.write_text(render_report(exchanges), encoding="utf-8")
        except OSError as error:
            demo.error(str(error))
    print(json.dumps([asdict(exchange) for exchange in exchanges], indent=2))
    return int(any(exchange.result.status != exchange.expected_status for exchange in exchanges))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:] or ["demo"]))
