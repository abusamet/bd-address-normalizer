# SPDX-License-Identifier: MIT
"""Command-line interface: check / batch / districts / demo."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import analyze_address, batch_csv, summarize
from .data import DISTRICTS

DEMO_ADDRESSES = [
    "Flat 4B, House 12, Road 5, Sector 10, Uttara, Dhaka 1230, "
    "near Uttara High School, phone 01712345678",
    "Kaliganj bazar er pashe, phone 01812345678",
    "Mirpur, Dhaka",
    "বাসা ৭, রোড ৩, ধানমন্ডি, ঢাকা, ফোন 01912345678, মসজিদের পাশে",
    "House 3, Road 2, Savar, Gazipur, phone 01612345678",
]


def _print_result(res, as_json: bool) -> None:
    if as_json:
        print(json.dumps(res.to_dict(), ensure_ascii=False, indent=2))
        return
    print(f"Grade : {res.grade} (score {res.score}/100)")
    print(f"Phone : {res.phone or '-'}")
    print(f"Place : {res.place or '-'}")
    print(f"District: {res.district or '-'}"
          + (f" ({res.division} Division, {res.district_source})"
             if res.district else ""))
    print(f"Normalized: {res.normalized or '-'}")
    if res.issues:
        print("Issues:")
        for issue in res.issues:
            print(f"  - {issue['code']}: {issue['en']}")
    if res.questions_en:
        print("Ask the customer:")
        for q in res.questions_en:
            print(f"  ? {q}")
        for q in res.questions_bn:
            print(f"  ? {q}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="bd-address",
        description="Normalize and score Bangladesh delivery addresses "
                    "before dispatch.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Check one address")
    p_check.add_argument("address", help="Free-text address")
    p_check.add_argument("--json", action="store_true", help="JSON output")
    p_check.add_argument(
        "--strict", action="store_true",
        help="Exit 1 unless the address is courier_ready",
    )

    p_batch = sub.add_parser("batch", help="Check a CSV of addresses")
    p_batch.add_argument("input", help="Input CSV with an address column")
    p_batch.add_argument("-o", "--output", help="Output CSV (default stdout)")
    p_batch.add_argument("--field", default="address",
                         help="Address column name (default: address)")
    p_batch.add_argument("--report", choices=["en", "bn"],
                         help="Also print a Markdown summary report")

    sub.add_parser("districts", help="List all 64 districts by division")
    sub.add_parser("demo", help="Run built-in fictional examples")

    args = parser.parse_args(argv)

    if args.command == "check":
        res = analyze_address(args.address)
        _print_result(res, args.json)
        if args.strict and res.grade != "courier_ready":
            return 1
        return 0

    if args.command == "batch":
        text = Path(args.input).read_text(encoding="utf-8-sig")
        try:
            out_csv = batch_csv(text, args.field)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        if args.output:
            Path(args.output).write_text(out_csv, encoding="utf-8")
            print(f"Wrote {args.output}", file=sys.stderr)
        else:
            sys.stdout.write(out_csv)
        if args.report:
            import csv as _csv
            import io as _io
            rows = list(_csv.DictReader(_io.StringIO(text)))
            results = [analyze_address(r.get(args.field, "")) for r in rows]
            print(summarize(results, args.report), file=sys.stderr)
        return 0

    if args.command == "districts":
        by_division: dict[str, list[str]] = {}
        for district, division in DISTRICTS.items():
            by_division.setdefault(division, []).append(district)
        for division in sorted(by_division):
            names = ", ".join(sorted(by_division[division]))
            print(f"{division} ({len(by_division[division])}): {names}")
        print(f"Total: {len(DISTRICTS)} districts")
        return 0

    if args.command == "demo":
        for addr in DEMO_ADDRESSES:
            print(f"INPUT: {addr}")
            _print_result(analyze_address(addr), as_json=False)
            print()
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
