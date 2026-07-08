"""
stac_reader.py

Utilities for reading STAC Item metadata.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from pyproj import CRS
from shapely.geometry import shape

from imagevalidation.models.tile import Band, Tile


# =============================================================================
# Public Functions
# =============================================================================

def read_item(metadata_file: str | Path) -> Tile:
    """
    Read a STAC Item metadata file and return a Tile object.

    Parameters
    ----------
    metadata_file : str | Path
        Path to the STAC Item metadata JSON.

    Returns
    -------
    Tile
    """

    metadata_file = Path(metadata_file)

    with open(metadata_file, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    _validate(metadata)

    properties = metadata["properties"]

    tile = Tile(
        id=metadata["id"],
        datetime=datetime.fromisoformat(
            properties["datetime"].replace("Z", "+00:00")
        ),
        crs=CRS.from_epsg(properties["proj:epsg"]),
        bbox=tuple(metadata["bbox"]),
        geometry=shape(metadata["geometry"]),
        metadata_path=metadata_file,
    )

    # -------------------------------------------------------------------------
    # Read raster bands
    # -------------------------------------------------------------------------

    for asset_name, asset in metadata["assets"].items():

        # Ignore assets that are not raster data
        if "href" not in asset:
            continue

        eo_band = asset.get("eo:bands", [{}])[0]
        raster_band = asset.get("raster:bands", [{}])[0]

        common_name = eo_band.get(
            "common_name",
            asset_name,
        ).lower()

        band = Band(
            name=eo_band.get(
                "name",
                asset_name,
            ),

            common_name=common_name,

            href=(
                metadata_file.parent /
                asset["href"]
            ).resolve(),

            scale=float(
                raster_band.get("scale", 1.0)
            ),

            offset=float(
                raster_band.get("offset", 0.0)
            ),

            data_type=raster_band.get(
                "data_type"
            ),

            description=raster_band.get(
                "description"
            ),

            unit=raster_band.get(
                "unit"
            ),

            center_wavelength=eo_band.get(
                "center_wavelength"
            ),

            wavelength_min=eo_band.get(
                "wavelength_min"
            ),

            wavelength_max=eo_band.get(
                "wavelength_max"
            ),
        )

        tile.add_band(band)
        
    print("=" * 60)
    print(f"Tile ID: {tile.id}")
    print(f"EPSG: {tile.epsg}")
    print(f"BBox: {tile.bbox}")
    print(f"Geometry Bounds: {tile.geometry.bounds}")
    print("=" * 60)

    return tile


def discover_items(folder: str | Path) -> list[Tile]:
    """
    Discover every STAC Item inside a folder.

    Parameters
    ----------
    folder : str | Path

    Returns
    -------
    list[Tile]
    """

    folder = Path(folder)

    if not folder.exists():
        raise FileNotFoundError(folder)

    if not folder.is_dir():
        raise NotADirectoryError(folder)

    tiles: list[Tile] = []

    for metadata_file in sorted(folder.glob("*.json")):

        try:

            tile = read_item(metadata_file)

            tiles.append(tile)

        except Exception:
            #
            # Ignore non-STAC JSON files
            #
            continue

    if len(tiles) == 0:
        raise RuntimeError(
            f"No STAC Items found in '{folder}'."
        )

    return tiles


# =============================================================================
# Internal Functions
# =============================================================================

def _validate(metadata: dict) -> None:
    """
    Validate the minimum STAC fields required by ImageValidation.
    """

    required_fields = [
        "id",
        "bbox",
        "geometry",
        "properties",
        "assets",
    ]

    for field in required_fields:

        if field not in metadata:

            raise ValueError(
                f"Missing required field '{field}'."
            )

    properties = metadata["properties"]

    required_properties = [
        "datetime",
        "proj:epsg",
    ]

    for field in required_properties:

        if field not in properties:

            raise ValueError(
                f"Missing required property '{field}'."
            )

    if len(metadata["assets"]) == 0:

        raise ValueError(
            "No raster assets found."
        )