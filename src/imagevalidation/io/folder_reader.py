"""
folder_reader.py

Reader for folders containing GeoTIFF raster bands without STAC metadata.

Each folder is treated as a single Tile, while each GeoTIFF inside
the folder becomes a Band.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import List

import rasterio
from pyproj import CRS, Transformer
from shapely.geometry import box

from imagevalidation.models.tile import Tile, Band


SUPPORTED_EXTENSIONS = (
    ".tif",
    ".tiff",
)


# =============================================================================
# Public API
# =============================================================================

def discover_folder(folder: str | Path) -> List[Tile]:
    """
    Discover a folder of GeoTIFF files.

    One folder corresponds to one Tile.

    Parameters
    ----------
    folder : str | Path

    Returns
    -------
    list[Tile]
    """

    folder = Path(folder)

    tif_files = sorted(
        [
            f
            for f in folder.iterdir()
            if f.is_file()
            and f.suffix.lower() in SUPPORTED_EXTENSIONS
        ]
    )

    if len(tif_files) == 0:
        return []

    tile = _create_tile(
        folder,
        tif_files,
    )

    return [tile]


# =============================================================================
# Internal
# =============================================================================

def _create_tile(
    folder: Path,
    tif_files: list[Path],
) -> Tile:
    """
    Create a Tile from a folder of GeoTIFF files.

    Spatial geometry is stored in EPSG:4326 so that it is
    compatible with the STAC reader and GroundPoint objects.

    The raster CRS is preserved in tile.crs for later
    coordinate transformation during sampling.
    """

    first = tif_files[0]

    with rasterio.open(first) as ds:

        if ds.crs is None:

            raise RuntimeError(
                f"{first.name} has no CRS."
            )

        raster_crs = CRS.from_user_input(ds.crs)

        left, bottom, right, top = ds.bounds

        #
        # Convert raster bounds to WGS84
        #
        transformer = Transformer.from_crs(
            raster_crs,
            CRS.from_epsg(4326),
            always_xy=True,
        )

        min_lon, min_lat = transformer.transform(
            left,
            bottom,
        )

        max_lon, max_lat = transformer.transform(
            right,
            top,
        )

        geometry = box(
            min_lon,
            min_lat,
            max_lon,
            max_lat,
        )

        bbox = (
            min_lon,
            min_lat,
            max_lon,
            max_lat,
        )

    tile = Tile(
        id=folder.name,
        datetime=datetime.min,
        crs=raster_crs,
        bbox=bbox,
        geometry=geometry,
    )

    #
    # Add every TIFF as a Band
    #
    for tif in tif_files:

        tile.add_band(
            _create_band(tif)
        )

    return tile


def _create_band(
    tif: Path,
) -> Band:
    """
    Create a Band from a GeoTIFF.
    """

    name = tif.stem

    return Band(
        name=name,
        common_name=name,
        href=tif.resolve(),
        scale=1.0,
        offset=0.0,
    )