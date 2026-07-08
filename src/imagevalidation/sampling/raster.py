"""
raster.py

Raster sampling utilities.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import rasterio

from imagevalidation.geometry.coordinates import reproject_point
from imagevalidation.models.ground_point import GroundPoint
from imagevalidation.models.tile import Band, Tile


# =============================================================================
# Data Models
# =============================================================================

@dataclass(slots=True)
class TileSample:
    """
    Represents the sampled values from a single image tile.
    """

    tile_id: str

    samples: dict[str, float | None]


# =============================================================================
# Internal
# =============================================================================

@lru_cache(maxsize=32)
def _open_raster(path: str):
    """
    Open a raster only once.

    Rasterio datasets remain cached during execution, greatly improving
    performance when sampling many points.
    """

    return rasterio.open(path)


# =============================================================================
# Public Functions
# =============================================================================

def sample_band(
    tile: Tile,
    band: Band,
    point: GroundPoint,
    apply_scale: bool = True,
):
    """
    Sample a single raster band.

    Parameters
    ----------
    tile : Tile

    band : Band

    point : GroundPoint

    apply_scale : bool

    Returns
    -------
    float | None
    """

    dataset = _open_raster(str(band.href))

    #
    # Convert the point into the raster CRS
    #
    x, y = reproject_point(
        point,
        tile.epsg,
    )

    #
    # Convert map coordinates to raster row/column
    #
    row, col = dataset.index(x, y)

    #
    # Outside raster?
    #
    if (
        row < 0
        or row >= dataset.height
        or col < 0
        or col >= dataset.width
    ):
        return None

    value = dataset.read(
        1,
        window=((row, row + 1),
                (col, col + 1))
    )[0, 0]

    #
    # NoData
    #
    if dataset.nodata is not None:

        if value == dataset.nodata:
            return None

    #
    # Apply scale / offset
    #
    if apply_scale:

        value = (
            value * band.scale
            + band.offset
        )

    return float(value)


def sample_tile(
    tile: Tile,
    point: GroundPoint,
    apply_scale: bool = True,
) -> TileSample:
    """
    Sample every band of a Tile.

    Parameters
    ----------
    tile : Tile

    point : GroundPoint

    apply_scale : bool

    Returns
    -------
    TileSample
    """

    samples = {}

    for band_name in tile.band_names:

        band = tile.get_band(band_name)

        samples[band_name] = sample_band(
            tile,
            band,
            point,
            apply_scale=apply_scale,
        )

    return TileSample(
        tile_id=tile.id,
        samples=samples,
    )