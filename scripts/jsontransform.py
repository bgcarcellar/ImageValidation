#!/usr/bin/env python3
"""
jsontransform.py

Convert a CSV containing validation points into the ImageValidation
ground truth JSON format.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


# =============================================================================
# Main
# =============================================================================

def main():

    parser = argparse.ArgumentParser(
        description="Convert CSV validation points to JSON."
    )

    parser.add_argument(
        "csv_file",
        type=Path,
        help="Input CSV file.",
    )

    parser.add_argument(
        "json_file",
        type=Path,
        help="Output JSON file.",
    )

    args = parser.parse_args()

    #
    # Read CSV
    #
    df = pd.read_csv(args.csv_file)

    #
    # Standardize column names
    #
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    #
    # Canonical ImageValidation schema
    #
    df = df.rename(
        columns={
            "lat": "latitude",
            "long": "longitude",
        }
    )

    #
    # Clean text columns
    #
    for column in df.select_dtypes(include="object"):

        df[column] = (
            df[column]
            .fillna("")
            .astype(str)
            .str.replace("\n", " ", regex=False)
            .str.strip()
        )

    #
    # Write JSON
    #
    records = df.to_dict(orient="records")

    with open(
        args.json_file,
        "w",
        encoding="utf-8",
    ) as f:

        json.dump(
            records,
            f,
            indent=4,
            ensure_ascii=False,
        )

    print(f"✓ Converted {len(records)} records")
    print(f"Output: {args.json_file}")


if __name__ == "__main__":
    main()