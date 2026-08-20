#!/usr/bin/env python3
"""
sample_points.py

Sample ground validation points from a folder of STAC Items.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from imagevalidation.io.json import (
    load_ground_points,
    save_ground_points,
)
from imagevalidation.sampling.sampler import Sampler


# =============================================================================
# Main
# =============================================================================

def main():

    parser = argparse.ArgumentParser(
        description=(
            "Sample ground validation points from satellite imagery."
        )
    )

    parser.add_argument(
        "ground_truth",
        type=Path,
        help="Input ground truth JSON file.",
    )

    parser.add_argument(
        "image_folder",
        type=Path,
        help="Folder containing the satellite imagery.",
    )

    parser.add_argument(
        "output",
        type=Path,
        help="Output JSON file.",
    )
    
    parser.add_argument(
        "--reader",
        choices=["stac", "folder"],
        default="stac",
        help=(
            "Image reader to use "
            "(default: stac)."
        ),
    )

    args = parser.parse_args()

    print("Loading ground points...")
    points = load_ground_points(args.ground_truth)

    print(f"Loading imagery using '{args.reader}' reader...")
    sampler = Sampler(
        image_folder=args.image_folder,
        reader=args.reader,
    )
    print(f"Loaded {len(sampler.tiles)} tiles")

    for tile in sampler.tiles:
        print(tile.id)
        print(tile.geometry.bounds)
    
    print(points[0].longitude)
    print(points[0].latitude)

    print(f"Sampling {len(points)} ground points...")
    points = sampler.sample_points(points)

    print("Saving output...")
    save_ground_points(
        points,
        args.output,
    )

    print("Done.")
    print(f"Output written to: {args.output}")


if __name__ == "__main__":
    main()