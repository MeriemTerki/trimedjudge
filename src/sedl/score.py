from __future__ import annotations

import argparse
from pathlib import Path

from .io import ROOT
from .report import write_report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--judgements", required=True)
    parser.add_argument("--out-dir", default="")
    args = parser.parse_args()
    judgements = Path(args.judgements)
    out_dir = Path(args.out_dir) if args.out_dir else judgements.parent
    if not args.out_dir and judgements.parent == ROOT / "results":
        out_dir = ROOT / "results" / "scored"
    write_report(judgements, out_dir)


if __name__ == "__main__":
    main()
