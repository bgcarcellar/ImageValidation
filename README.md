# ImageValidation

A modular Python framework for extracting satellite image pixel values from ground validation points using STAC metadata.

---

## Overview

ImageValidation is a lightweight and extensible framework designed to automate the extraction of satellite image values at known ground validation locations. The framework supports multispectral satellite imagery organized as **SpatioTemporal Asset Catalog (STAC)** Items, where each spectral band is stored as an individual GeoTIFF file and described through a STAC metadata document.

Unlike scripts written for a single dataset, ImageValidation is built around reusable data models and modular processing components. It automatically identifies raster bands from the STAC metadata, applies radiometric scaling and offsets, handles multiple overlapping image tiles, and exports sampled reflectance values for subsequent statistical validation and accuracy assessment.

The framework is intended for applications such as

- Satellite image validation
- Ground truth sampling
- Reflectance comparison
- Accuracy assessment
- Atmospheric correction evaluation
- Multi-sensor comparison

---

## Features

- Modular architecture
- STAC-compliant image reader
- Automatic band discovery from metadata
- Support for multispectral imagery stored as separate GeoTIFF files
- Automatic application of scale and offset values
- Coordinate transformation between geographic and projected coordinate systems
- Sampling of multiple overlapping raster tiles
- Averaging of overlapping pixel values
- JSON-based processing pipeline
- CSV export for spreadsheet analysis

---

## Project Structure

```
ImageValidation/
│
├── data/
│
├── scripts/
│   ├── jsontransform.py
│   ├── sample_points.py
│   └── json_to_csv.py
│
├── src/
│   └── imagevalidation/
│
│       ├── geometry/
│       ├── io/
│       ├── models/
│       ├── sampling/
│       └── validation/
│
└── outputs/
```

---

## Framework Architecture

The framework follows a layered architecture.

```
Ground Truth JSON
        │
        ▼
GroundPoint
        │
        ▼
Find Candidate Tiles
        │
        ▼
Sample Raster Bands
        │
        ▼
Average Overlapping Tiles
        │
        ▼
Output JSON / CSV
```

The framework is organized into four major components.

| Module | Responsibility |
|---------|----------------|
| **models** | Core data structures (`GroundPoint`, `Tile`, `Band`) |
| **io** | Reading and writing JSON files and STAC metadata |
| **geometry** | Coordinate transformation and spatial operations |
| **sampling** | Raster sampling and overlap handling |

---

## Input Requirements

The framework requires two inputs.

### 1. Ground Validation Points

Ground truth points are stored as a JSON file with the following schema.

```json
[
    {
        "id": 1,
        "latitude": 34.0123,
        "longitude": 131.3762,
        "location_area": "Forest"
    }
]
```

The JSON file can be generated directly from a CSV using

```
scripts/jsontransform.py
```

---

### 2. Satellite Imagery

The imagery directory must contain

- STAC Item metadata (`*.json`)
- Individual GeoTIFF bands

Example

```
Planet_SR/

scene.json

blue.tif
green.tif
red.tif
nir.tif
```

The framework automatically discovers all raster bands from the STAC metadata.

---

## Quick Start

### Step 1

Convert the validation CSV into the ImageValidation JSON format.

```bash
python scripts/jsontransform.py \
    data/validation_points.csv \
    data/ground_truth.json
```

---

### Step 2

Sample the satellite imagery.

```bash
python scripts/sample_points.py \
    data/ground_truth.json \
    Planet_SR \
    outputs/output.json
```

---

### Step 3

Convert the JSON output into a spreadsheet.

```bash
python scripts/json_to_csv.py \
    outputs/output.json \
    outputs/output.csv
```

---

## Output

Each sampled point contains

- Ground point information
- User attributes
- Spectral band values
- Number of overlapping image tiles
- IDs of contributing tiles

Example

```json
{
    "id": 1,
    "latitude": 34.0123,
    "longitude": 131.3762,
    "location_area": "Forest",

    "blue": 0.182,
    "green": 0.165,
    "red": 0.154,
    "nir": 0.412,

    "num_tiles": 2,

    "source_tiles": [
        "Tile01",
        "Tile02"
    ]
}
```

---

## Public API

The framework exposes a small public API.

```python
from imagevalidation.io.json import (
    load_ground_points,
    save_ground_points,
)

from imagevalidation.sampling.sampler import Sampler
```

Typical workflow

```python
points = load_ground_points(
    "ground_truth.json"
)

sampler = Sampler(
    "Planet_SR"
)

points = sampler.sample_points(points)

save_ground_points(
    points,
    "output.json"
)
```

---

## Documentation

Additional documentation is available in

- USER_GUIDE.md
- API_REFERENCE.md

---

## License

Creative Commons License