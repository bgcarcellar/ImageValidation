#!/usr/bin/env python3
"""
assign_projection.py

Assign a CRS to every GeoTIFF in a folder without modifying
the pixel values or geotransform.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import rasterio


def main():

    parser = argparse.ArgumentParser(
        description="Assign a CRS to every GeoTIFF in a folder."
    )

    parser.add_argument(
        "--input_folder",
        required=True,
        type=Path,
        help="Folder containing GeoTIFF files."
    )

    parser.add_argument(
        "--epsg",
        required=True,
        type=int,
        help="EPSG code to assign."
    )

    args = parser.parse_args()

    tif_files = sorted(args.input_folder.glob("*.tif"))

    if not tif_files:
        print("No TIFF files found.")
        return

    for tif in tif_files:

        with rasterio.open(tif, "r+") as ds:

            old_crs = ds.crs

            ds.crs = rasterio.crs.CRS.from_epsg(args.epsg)

        print(
            f"{tif.name}: "
            f"{old_crs} -> EPSG:{args.epsg}"
        )

    print(f"\nUpdated {len(tif_files)} files.")


if __name__ == "__main__":
    main()