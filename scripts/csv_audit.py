#!/usr/bin/env python3
"""Audit CSV quoting, duplicate records, and spreadsheet formula risks."""

import argparse
import csv
import io
import sys
from pathlib import Path


def validate_quotes(text):
    """Reject quotes that Python's strict CSV reader still allows in bare fields."""
    state = "start"
    line = 1
    for index, char in enumerate(text):
        if state == "quoted":
            if char == '"':
                state = "closed"
            elif char == "\n" or (char == "\r" and text[index + 1:index + 2] != "\n"):
                line += 1
            continue
        if char == '"':
            if state not in ("start", "closed"):
                raise ValueError(f"line {line}: quote inside an unquoted field")
            state = "quoted"
        elif char == ",":
            state = "start"
        elif char == "\r":
            if text[index + 1:index + 2] != "\n":
                raise ValueError(f"line {line}: bare carriage return outside a quoted field")
            state = "start"
        elif char == "\n":
            state = "start"
            line += 1
        elif state == "closed":
            raise ValueError(f"line {line}: unexpected character after a closing quote")
        else:
            state = "bare"
    if state == "quoted":
        raise ValueError(f"line {line}: unterminated quoted field")


def formula_risk(cell):
    return cell.startswith(("\t", "\r", "\n")) or cell.lstrip().startswith(
        ("=", "+", "-", "@", "\uff1d", "\uff0b", "\uff0d", "\uff20")
    )


def read_records(source):
    with source.open(encoding="utf-8-sig", newline="") as handle:
        text = handle.read()
    validate_quotes(text)
    records = [row or [""] for row in csv.reader(io.StringIO(text, newline=""), strict=True)]
    if not records:
        raise ValueError("CSV must contain at least one field")
    width = len(records[0])
    for number, row in enumerate(records, 1):
        if len(row) != width:
            raise ValueError(f"record {number}: expected {width} fields, got {len(row)}")
    return records


def audit(records, has_header=False):
    first_seen = {}
    duplicates = []
    formulas = []
    for number, row in enumerate(records, 1):
        if number != 1 or not has_header:
            key = tuple(row)
            if key in first_seen:
                duplicates.append((number, first_seen[key]))
            else:
                first_seen[key] = number
        for column, cell in enumerate(row, 1):
            if formula_risk(cell):
                formulas.append((number, column))
    return duplicates, formulas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 comma-separated file")
    parser.add_argument("--header", action="store_true", help="exclude the header from duplicate checks")
    parser.add_argument("--safe-output", type=Path, metavar="CSV", help="write a formula-neutralized copy")
    args = parser.parse_args()
    try:
        records = read_records(args.input)
        duplicates, formulas = audit(records, args.header)
        if args.safe_output is not None:
            if args.safe_output.resolve() == args.input.resolve() or (
                args.safe_output.exists() and args.safe_output.samefile(args.input)
            ):
                raise ValueError("the output must differ from the input")
            with args.safe_output.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.writer(handle, quoting=csv.QUOTE_ALL)
                for row in records:
                    writer.writerow(["'" + cell if formula_risk(cell) else cell for cell in row])
    except (OSError, UnicodeError, ValueError, csv.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    for number, first in duplicates:
        print(f"Duplicate record {number} (first seen at record {first})")
    for number, column in formulas:
        print(f"Formula risk at record {number}, column {column}")
    print(f"{len(records)} records | {len(duplicates)} duplicates | {len(formulas)} formula risks")
    if args.safe_output is not None:
        print(f"Wrote neutralized CSV to {args.safe_output}")
    return 1 if duplicates or formulas else 0


if __name__ == "__main__":
    sys.exit(main())
