#!/usr/bin/env python3
"""Tidefall Momentum sandbox entrypoint (predicted-stocks-week-01).

The live bot is bot.py and runs on the entrant's own machine against
predicted.gg. This offline sandbox program only copies the bind receipt
PREDICTED.json from the repository root to the output directory, exactly
as the competition rules require. Standard library only, no network.
"""
import os
import shutil
import sys
from pathlib import Path


def main() -> int:
    repo_dir = Path(os.environ.get("MAKEFUN_BOT_DIR", Path(__file__).resolve().parent))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    src = repo_dir / "PREDICTED.json"
    if not src.is_file():
        print(f"PREDICTED.json missing beside main.py in {repo_dir}", file=sys.stderr)
        return 1
    if src.stat().st_size > 16384:  # bind_file gate cap in the kit rules
        print("PREDICTED.json exceeds the 16384-byte bind cap", file=sys.stderr)
        return 1
    output_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, output_dir / "PREDICTED.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
