"""Entry point chạy các thực nghiệm E1-E4."""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(
        description="License Plate Recognition Experiments"
    )

    parser.add_argument(
        "--experiment",
        choices=["e1", "e2", "e3", "e4"],
        required=True,
    )

    parser.add_argument(
        "--confirm-protocol",
        action="store_true",
    )

    args = parser.parse_args()

    commands = {
        "e1": ["experiments/run_e1.py"],
        "e2": ["experiments/run_e2.py"],
        "e3": ["experiments/run_e3_e4.py", "--only", "e3"],
        "e4": ["experiments/run_e3_e4.py", "--only", "e4"],
    }

    command = commands[args.experiment]

    if args.experiment in ("e3", "e4"):
        if not args.confirm_protocol:
            parser.error("E3/E4 requires --confirm-protocol")

        command.append("--confirm-protocol")

    subprocess.run(
        [sys.executable, *command],
        cwd=ROOT,
        check=True,
    )


if __name__ == "__main__":
    main()