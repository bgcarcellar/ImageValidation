"""
coordinates.py

Spatial utility functions for ImageValidation.
"""

from __future__ import annotations

from functools import lru_cache

from pyproj import Transformer
from shapely.geometry import Point

from imagevalidation.models.ground_point import GroundPoint
from imagevalidation.models.tile import Tile


# =============================================================================
# Internal
# =============================================================================

@lru_cache(maxsize=32)
def _get_transformer(
    source_epsg: int,
    destination_epsg: int,
) -> Transformer:
    """
    Cache CRS transformers to avoid recreating them repeatedly.
    """

    return Transformer.from_crs(
        f"EPSG:{source_epsg}",
        f"EPSG:{destination_epsg}",
        always_xy=True,
    )


# =============================================================================
# Public Functions
# =============================================================================

def reproject_point(
    point: GroundPoint,
    destination_epsg: int,
    source_epsg: int = 4326,
) -> tuple[float, float]:
    """
    Reproject a GroundPoint to another CRS.

    Parameters
    ----------
    point : GroundPoint

    destination_epsg : int

    source_epsg : int, default=4326

    Returns
    -------
    tuple
        (x, y)
    """

    transformer = _get_transformer(
        source_epsg,
        destination_epsg,
    )

    return transformer.transform(
        point.longitude,
        point.latitude,
    )


def point_in_tile(
    point: GroundPoint,
    tile: Tile,
) -> bool:
    """
    Determine whether a GroundPoint lies inside a Tile.

    Parameters
    ----------
    point : GroundPoint

    tile : Tile

    Returns
    -------
    bool
    """

    x, y = reproject_point(
        point,
        tile.epsg,
    )

    return tile.geometry.intersects(
        Point(
            point.longitude,
            point.latitude,
        )

    )


def find_candidate_tiles(
    point: GroundPoint,
    tiles: list[Tile],
) -> list[Tile]:
    """
    Find every tile that overlaps a GroundPoint.

    Parameters
    ----------
    point : GroundPoint

    tiles : list[Tile]

    Returns
    -------
    list[Tile]
    """

    candidates = []

    for tile in tiles:

        if point_in_tile(point, tile):
            candidates.append(tile)

    return candidates