#!/usr/bin/env python3
"""
json_to_csv.py

Convert an ImageValidation JSON output into a CSV file.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def main():

    parser = argparse.ArgumentParser(
        description="Convert ImageValidation JSON to CSV."
    )

    parser.add_argument(
        "json_file",
        type=Path,
        help="Input JSON file."
    )

    parser.add_argument(
        "csv_file",
        type=Path,
        help="Output CSV file."
    )

    args = parser.parse_args()

    #
    # Read JSON
    #
    with open(args.json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    #
    # Flatten list of dictionaries into a DataFrame
    #
    df = pd.json_normalize(data)

    #
    # Write CSV
    #
    df.to_csv(
        args.csv_file,
        index=False,
        encoding="utf-8"
    )

    print(f"✓ Converted {len(df)} records")
    print(f"Output: {args.csv_file}")


if __name__ == "__main__":
    main()