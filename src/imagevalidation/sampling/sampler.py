"""
sampler.py

High-level sampling engine for ImageValidation.
"""

from __future__ import annotations

from pathlib import Path

from imagevalidation.geometry.coordinates import find_candidate_tiles
from imagevalidation.io.stac_reader import discover_items
from imagevalidation.io.folder_reader import discover_folder
from imagevalidation.models.ground_point import GroundPoint
from imagevalidation.models.tile import Tile
from imagevalidation.sampling.raster import TileSample, sample_tile


class Sampler:
    """
    High-level sampling engine.
    """

    def __init__(
        self,
        image_folder: str | Path,
        reader: str = "stac",
    ):
        """
        Parameters
        ----------
        image_folder : str | Path
            Folder containing the imagery.

        reader : str
            Image reader to use.

            Supported values:
                - "stac"
                - "folder"
        """

        if reader.lower() == "stac":

            self.tiles = discover_items(
                image_folder
            )

        elif reader.lower() == "folder":

            self.tiles = discover_folder(
                image_folder
            )

        else:

            raise ValueError(
                f"Unsupported reader '{reader}'. "
                "Supported readers are: "
                "'stac', 'folder'."
            )

    # -------------------------------------------------------------------------
    # Public API
    # -------------------------------------------------------------------------

    def sample_point(
        self,
        point: GroundPoint,
    ) -> GroundPoint:
        """
        Sample a single GroundPoint.

        Parameters
        ----------
        point : GroundPoint

        Returns
        -------
        GroundPoint
        """

        candidate_tiles = find_candidate_tiles(
            point,
            self.tiles,
        )

        #
        # Point lies outside every image
        #
        if len(candidate_tiles) == 0:

            point.set_sample("num_tiles", 0)
            point.set_sample("source_tiles", [])

            return point

        tile_samples: list[TileSample] = []

        for tile in candidate_tiles:

            tile_samples.append(
                sample_tile(
                    tile,
                    point,
                )
            )

        averaged = self._average_samples(
            tile_samples
        )

        for band_name, value in averaged.items():

            point.set_sample(
                band_name,
                value,
            )

        point.set_sample(
            "num_tiles",
            len(tile_samples),
        )

        point.set_sample(
            "source_tiles",
            [
                sample.tile_id
                for sample in tile_samples
            ],
        )

        return point

    def sample_points(
        self,
        points: list[GroundPoint],
    ) -> list[GroundPoint]:
        """
        Sample multiple GroundPoints.

        Parameters
        ----------
        points : list[GroundPoint]

        Returns
        -------
        list[GroundPoint]
        """

        results = []

        for point in points:

            results.append(
                self.sample_point(point)
            )

        return results

    # -------------------------------------------------------------------------
    # Internal
    # -------------------------------------------------------------------------

    def _average_samples(
        self,
        tile_samples: list[TileSample],
    ) -> dict[str, float | None]:
        """
        Average sampled values across overlapping tiles.

        None values are ignored.

        Parameters
        ----------
        tile_samples : list[TileSample]

        Returns
        -------
        dict
        """

        averaged = {}

        #
        # Determine every sampled band
        #
        bands = set()

        for sample in tile_samples:

            bands.update(
                sample.samples.keys()
            )

        #
        # Average each band independently
        #
        for band in sorted(bands):

            values = []

            for sample in tile_samples:

                value = sample.samples.get(band)

                if value is not None:

                    values.append(value)

            if len(values) == 0:

                averaged[band] = None

            else:

                averaged[band] = (
                    sum(values) / len(values)
                )

        return averaged