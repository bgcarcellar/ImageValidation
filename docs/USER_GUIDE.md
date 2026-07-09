# ImageValidation User Guide

Version 1.0

---

# Table of Contents

1. Introduction
2. Workflow Overview
3. Project Structure
4. Preparing Ground Validation Data
5. Converting CSV to JSON
6. Preparing Satellite Imagery
7. Running the Sampler
8. Sampling Workflow
9. Handling Multiple Overlapping Tiles
10. Output Format
11. Exporting Results to CSV
12. Typical Workflow
13. Common Errors
14. Assumptions
15. Supported STAC Metadata

---

# 1. Introduction

ImageValidation is a Python framework developed for extracting multispectral satellite image values at known ground validation locations. The framework uses STAC (SpatioTemporal Asset Catalog) metadata to automatically discover raster bands, read image metadata, sample pixel values, and export the results for quantitative validation.

Unlike sensor-specific scripts, ImageValidation is designed as a reusable and extensible framework capable of supporting different satellite products that follow the STAC specification.

Typical applications include:

- Satellite image validation
- Atmospheric correction assessment
- Reflectance comparison
- Sensor intercomparison
- Land cover validation
- Accuracy assessment

---

# 2. Workflow Overview

The complete processing workflow is illustrated below.

```
Validation Points (CSV)
            │
            ▼
jsontransform.py
            │
            ▼
Ground Truth JSON
            │
            ▼
sample_points.py
            │
            ▼
Sampled JSON
            │
            ▼
json_to_csv.py
            │
            ▼
CSV for Statistical Analysis
```

---

# 3. Project Structure

```
ImageValidation/
│
├── data/
│
├── outputs/
│
├── scripts/
│   ├── jsontransform.py
│   ├── sample_points.py
│   └── json_to_csv.py
│
├── src/
│   └── imagevalidation/
│       ├── geometry/
│       ├── io/
│       ├── models/
│       ├── sampling/
│       └── validation/
│
└── README.md
```

---

# 4. Preparing Ground Validation Data

Ground validation points should initially be stored in CSV format.

Example

| ID | Lat | Long | Location Area |
|----|-----|------|---------------|
|1|34.0123|131.3762|Forest|
|2|34.0145|131.3779|Grass|

Requirements

- Latitude and longitude must be in **EPSG:4326 (WGS84)**.
- The CSV may contain additional descriptive fields.
- The first three required fields are:
  - ID
  - Latitude
  - Longitude

---

# 5. Converting CSV to JSON

ImageValidation internally uses JSON as the standard input format.

Execute

```bash
python scripts/jsontransform.py \
    data/validation_points.csv \
    data/ground_truth.json
```

Expected output

```
✓ Converted 33 records
Output: data/ground_truth.json
```

Generated JSON

```json
{
    "id":1,
    "latitude":34.0123,
    "longitude":131.3762,
    "location_area":"Forest"
}
```

---

# 6. Preparing Satellite Imagery

The satellite image folder should contain

- One or more STAC Item metadata files
- Individual GeoTIFF raster bands

Example

```
Planet_SR/

scene.json

blue.tif
green.tif
red.tif
nir.tif
```

The framework automatically

- discovers every STAC Item
- identifies raster bands
- reads scale and offset values
- loads image geometry
- associates raster bands with their metadata

No manual configuration is necessary.

---

# 7. Running the Sampler

Execute

```bash
python scripts/sample_points.py \
    data/ground_truth.json \
    Planet_SR \
    outputs/output.json
```

Arguments

| Argument | Description |
|----------|-------------|
|ground_truth.json|Ground validation JSON|
|Planet_SR|Folder containing STAC Items|
|output.json|Output JSON|

Example console output

```
Loading ground points...

Loading STAC Items...

Sampling 33 ground points...

Saving output...

Done.
```

---

# 8. Sampling Workflow

For every ground validation point, ImageValidation performs the following operations.

1. Load the ground point.

2. Determine every STAC image tile containing the point.

3. Reproject the point into the raster coordinate system.

4. Read every available raster band.

5. Apply scale and offset values.

6. Handle overlapping image tiles.

7. Compute average pixel values.

8. Store sampled values.

---

# 9. Handling Multiple Overlapping Tiles

A ground point may intersect multiple satellite image tiles.

Instead of selecting only one tile, ImageValidation

- samples every overlapping tile
- averages the sampled values
- records every contributing tile

Example

```json
{
    "num_tiles":2,

    "source_tiles":[
        "Tile01",
        "Tile02"
    ]
}
```

---

# 10. Output Format

Each output record contains

- Original ground truth information
- User-defined attributes
- Sampled reflectance values
- Number of overlapping tiles
- Source tile identifiers

Example

```json
{
    "id":1,

    "latitude":34.0123,

    "longitude":131.3762,

    "location_area":"Forest",

    "blue":0.183,

    "green":0.172,

    "red":0.161,

    "nir":0.401,

    "num_tiles":2,

    "source_tiles":[
        "Tile01",
        "Tile02"
    ]
}
```

---

# 11. Exporting Results to CSV

To facilitate spreadsheet-based analysis,

run

```bash
python scripts/json_to_csv.py \
    outputs/output.json \
    outputs/output.csv
```

The resulting CSV can be opened using

- Microsoft Excel
- LibreOffice Calc
- Google Sheets
- Microsoft Power BI
- Python pandas
- R

---

# 12. Typical Workflow

```
Validation Points.csv

↓

Ground Truth JSON

↓

Satellite Sampling

↓

Output JSON

↓

Output CSV

↓

Statistical Analysis
```

The CSV can subsequently be used for

- RMSE
- MAE
- Correlation
- Spectral Angle Mapper (SAM)
- Scatter plots
- Sensor comparison
- Atmospheric correction assessment

---

# 13. Common Errors

## Missing longitude

```
ValueError:
Missing required field 'longitude'
```

Cause

Ground truth JSON does not follow the ImageValidation schema.

Solution

Re-run

```
jsontransform.py
```

---

## No STAC Items found

```
RuntimeError:
No STAC Items found.
```

Cause

Incorrect image directory.

---

## No overlapping tiles

Output

```
num_tiles = 0
```

Possible causes

- Point outside image extent
- Incorrect coordinate reference system
- Invalid STAC geometry

---

## Raster band missing

Cause

A raster referenced by the STAC metadata cannot be found.

---

# 14. Assumptions

ImageValidation assumes

- Ground validation points are stored in EPSG:4326.
- STAC metadata follows the official STAC specification.
- Raster files referenced by the STAC Item exist in the same directory.
- Scale and offset values are stored within the STAC metadata.
- Every raster band represents a single spectral band.

---

# 15. Supported STAC Metadata

ImageValidation currently relies on the following STAC Item fields.

## Required Item Fields

| Field | Purpose |
|--------|---------|
|id|Tile identifier|
|geometry|Tile footprint used for spatial intersection|
|bbox|Bounding box|
|properties|Image metadata|
|assets|Raster band definitions|

---

## Required Properties

| Property | Purpose |
|----------|---------|
|datetime|Acquisition date and time|
|proj:epsg|Projected CRS used by the raster|

---

## Asset Information

Each raster asset should contain

| Field | Purpose |
|--------|---------|
|href|Raster filename|
|eo:bands|Band metadata|
|raster:bands|Raster metadata|

---

## EO Band Metadata

ImageValidation currently uses

| Field | Purpose |
|--------|---------|
|name|Band name|
|common_name|Standardized band name|
|center_wavelength|Optional spectral information|

---

## Raster Band Metadata

The following fields are supported.

| Field | Purpose |
|--------|---------|
|scale|Radiometric scaling factor|
|offset|Radiometric offset|
|data_type|Raster data type|
|description|Band description|
|unit|Measurement unit|

---

# 16. Future Extensions

Planned enhancements include

- RMSE computation
- Mean Absolute Error (MAE)
- Spectral Angle Mapper (SAM)
- Correlation analysis
- Automatic scatter plot generation
- Validation reports
- Additional raster statistics
- Support for hyperspectral imagery
- Batch validation of multiple image collections

---