import argparse
import sys
from pathlib import Path

from .runner import run


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="availability_checker",
        description="Check Disney Fort Wilderness availability and notify on hits.",
    )
    parser.add_argument(
        "--config", "-c",
        type=Path,
        default=Path("config.yaml"),
        help="Path to YAML config file (default: ./config.yaml)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run the check but skip sending notifications.",
    )
    args = parser.parse_args()

    if not args.config.exists():
        print(f"Config file not found: {args.config}", file=sys.stderr)
        print(
            "Copy config.example.yaml to config.yaml and edit it first.",
            file=sys.stderr,
        )
        sys.exit(2)

    sys.exit(run(args.config, dry_run=args.dry_run))


if __name__ == "__main__":
    main()
