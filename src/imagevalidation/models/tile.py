"""
tile.py

Data models representing STAC Items and their raster bands.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from pyproj import CRS
from shapely.geometry import Polygon


# -----------------------------------------------------------------------------
# Band
# -----------------------------------------------------------------------------

@dataclass(slots=True)
class Band:
    """
    Represents a single raster band belonging to a STAC Item.
    """

    # STAC band information
    name: str
    common_name: str

    # Absolute path to the raster file
    href: Path

    # Reflectance conversion
    scale: float = 1.0
    offset: float = 0.0

    # Raster metadata
    data_type: Optional[str] = None
    description: Optional[str] = None
    unit: Optional[str] = None

    # Spectral information
    center_wavelength: Optional[float] = None
    wavelength_min: Optional[float] = None
    wavelength_max: Optional[float] = None

    @property
    def filename(self) -> str:
        """
        Returns the raster filename.

        Example
        -------
        m2_P1_composite_blue_B1.tif
        """
        return self.href.name


# -----------------------------------------------------------------------------
# Tile
# -----------------------------------------------------------------------------

@dataclass(slots=True)
class Tile:
    """
    Represents one STAC Item (image tile).
    """

    # STAC Item metadata
    id: str
    datetime: datetime

    # Spatial information
    crs: CRS
    bbox: tuple[float, float, float, float]
    geometry: Polygon

    # Band collection
    bands: dict[str, Band] = field(default_factory=dict)

    # Metadata JSON path
    metadata_path: Optional[Path] = None

    # -------------------------------------------------------------------------
    # Convenience properties
    # -------------------------------------------------------------------------

    @property
    def band_names(self) -> list[str]:
        """
        Returns all available common band names.

        Example
        -------
        ['blue', 'green', 'red', 'nir']
        """
        return sorted(self.bands.keys())

    @property
    def num_bands(self) -> int:
        """
        Number of raster bands.
        """
        return len(self.bands)

    @property
    def epsg(self) -> int:
        """
        Returns the EPSG code.
        """
        return self.crs.to_epsg()

    @property
    def centroid(self):
        """
        Returns the centroid of the tile footprint.
        """
        return self.geometry.centroid

    # -------------------------------------------------------------------------
    # Helper methods
    # -------------------------------------------------------------------------

    def has_band(self, band_name: str) -> bool:
        """
        Check whether a band exists.

        Parameters
        ----------
        band_name : str

        Returns
        -------
        bool
        """
        return band_name.lower() in self.bands

    def get_band(self, band_name: str) -> Band:
        """
        Retrieve a band.

        Parameters
        ----------
        band_name : str

        Returns
        -------
        Band

        Raises
        ------
        KeyError
            If the requested band does not exist.
        """
        return self.bands[band_name.lower()]

    def add_band(self, band: Band) -> None:
        """
        Add a band to the tile.

        Parameters
        ----------
        band : Band
        """
        self.bands[band.common_name.lower()] = band