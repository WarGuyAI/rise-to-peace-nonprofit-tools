"""Command line: python -m nonprofit_tools.cli check people.csv"""
from __future__ import annotations

import argparse
import csv
import sys

from .dedupe import find_duplicates
from .validate import validate_csv


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="nonprofit_tools", description="Check a people CSV.")
    p.add_argument("command", choices=["check"])
    p.add_argument("csv_path")
    args = p.parse_args(argv)

    issues = validate_csv(args.csv_path)
    for it in issues:
        print(f"row {it.row}: {it.field}: {it.message}")

    with open(args.csv_path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    dups = find_duplicates(rows)
    for d in dups:
        print(f"rows {d['rows'][0]} and {d['rows'][1]}: possible duplicate ({d['strength']}): {', '.join(d['reasons'])}")

    print(f"\n{len(rows)} rows, {len(issues)} issues, {len(dups)} possible duplicates")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
