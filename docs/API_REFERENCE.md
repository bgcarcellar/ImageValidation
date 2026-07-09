# ImageValidation API Reference

Version 1.0

---

# Table of Contents

1. Introduction
2. Core Data Models
3. Input / Output Module
4. Geometry Module
5. Sampling Module
6. Public Workflow
7. Design Philosophy

---

# 1. Introduction

This document describes the public programming interface (API) of the ImageValidation framework.

Only the documented classes and functions are considered part of the stable public API. Internal helper functions and private methods may change between releases without notice.

The framework is organized around three core domain objects:

```
GroundPoint
        │
        ▼
Tile
        │
        ▼
Band
```

Every module either creates these objects or operates on them.

---

# 2. Core Data Models

## GroundPoint

```
imagevalidation.models.ground_point.GroundPoint
```

Represents one ground validation point.

### Attributes

| Attribute | Type | Description |
|----------|------|-------------|
|id|int|Unique point identifier|
|longitude|float|Longitude (EPSG:4326)|
|latitude|float|Latitude (EPSG:4326)|
|attributes|dict|User-defined metadata|
|samples|dict|Sampled raster values|

---

### Property

#### coordinates

Returns

```python
(longitude, latitude)
```

---

### Methods

#### has_attribute(name)

Returns

```python
bool
```

Example

```python
point.has_attribute("location_area")
```

---

#### get_attribute(name)

Returns the attribute value.

Example

```python
landcover = point.get_attribute(
    "location_area"
)
```

---

#### set_attribute(name, value)

Adds or updates an attribute.

Example

```python
point.set_attribute(
    "observer",
    "Bien"
)
```

---

#### has_sample(name)

Returns True if the sampled value exists.

Example

```python
point.has_sample("red")
```

---

#### get_sample(name)

Returns a sampled value.

Example

```python
red = point.get_sample("red")
```

---

#### set_sample(name, value)

Stores a sampled raster value.

Example

```python
point.set_sample(
    "nir",
    0.4213
)
```

---

## Tile

```
imagevalidation.models.tile.Tile
```

Represents one satellite image tile.

### Attributes

| Attribute | Description |
|----------|-------------|
|id|Tile identifier|
|datetime|Acquisition datetime|
|bbox|Bounding box|
|geometry|Image footprint|
|crs|Projected CRS|
|bands|Dictionary of raster bands|

---

### Methods

#### add_band()

Adds a Band object to the tile.

Example

```python
tile.add_band(band)
```

---

#### get_band()

Returns a Band.

Example

```python
red = tile.get_band("red")
```

---

#### band_names

Returns

```python
list[str]
```

Example

```python
for band in tile.band_names:
    print(band)
```

---

## Band

```
imagevalidation.models.tile.Band
```

Represents one raster band.

### Attributes

| Attribute | Description |
|----------|-------------|
|name|Band name|
|common_name|Standardized band name|
|href|Raster filename|
|scale|Radiometric scale factor|
|offset|Radiometric offset|
|center_wavelength|Optional wavelength|

---

# 3. Input / Output Module

Package

```
imagevalidation.io
```

---

## load_ground_points()

```python
load_ground_points(json_file)
```

Reads a ground truth JSON file.

### Parameters

| Name | Type |
|------|------|
|json_file|str or Path|

### Returns

```python
list[GroundPoint]
```

### Example

```python
from imagevalidation.io.json import load_ground_points

points = load_ground_points(
    "ground_truth.json"
)
```

---

## save_ground_points()

```python
save_ground_points(points, json_file)
```

Writes sampled GroundPoint objects to JSON.

### Example

```python
from imagevalidation.io.json import save_ground_points

save_ground_points(
    points,
    "output.json"
)
```

---

## read_item()

```python
read_item(metadata_file)
```

Reads a single STAC Item.

### Returns

```python
Tile
```

### Example

```python
from imagevalidation.io.stac_reader import read_item

tile = read_item(
    "scene.json"
)
```

---

## discover_items()

```python
discover_items(folder)
```

Reads every STAC Item inside a directory.

### Returns

```python
list[Tile]
```

### Example

```python
from imagevalidation.io.stac_reader import discover_items

tiles = discover_items(
    "Planet_SR"
)
```

---

# 4. Geometry Module

Package

```
imagevalidation.geometry
```

---

## reproject_point()

```python
reproject_point(
    point,
    destination_epsg
)
```

Reprojects a GroundPoint into another CRS.

### Returns

```python
(x, y)
```

### Example

```python
x, y = reproject_point(
    point,
    32652
)
```

---

## point_in_tile()

```python
point_in_tile(
    point,
    tile
)
```

Checks whether a GroundPoint lies inside the STAC footprint.

### Returns

```python
bool
```

### Example

```python
inside = point_in_tile(
    point,
    tile
)
```

---

## find_candidate_tiles()

```python
find_candidate_tiles(
    point,
    tiles
)
```

Finds every overlapping image tile.

### Returns

```python
list[Tile]
```

### Example

```python
tiles = find_candidate_tiles(
    point,
    all_tiles
)
```

---

# 5. Sampling Module

Package

```
imagevalidation.sampling
```

---

## sample_band()

```python
sample_band(
    tile,
    band,
    point
)
```

Samples one raster band.

### Returns

```python
float
```

or

```python
None
```

### Example

```python
value = sample_band(
    tile,
    red_band,
    point
)
```

---

## sample_tile()

```python
sample_tile(
    tile,
    point
)
```

Samples every raster band within one tile.

### Returns

```python
TileSample
```

### Example

```python
sample = sample_tile(
    tile,
    point
)
```

---

## TileSample

Represents sampled values from one image tile.

### Attributes

| Attribute | Description |
|----------|-------------|
|tile_id|Tile identifier|
|samples|Dictionary of sampled band values|

---

## Sampler

```
imagevalidation.sampling.sampler.Sampler
```

High-level sampling engine.

This is the primary entry point of the framework.

---

### Constructor

```python
Sampler(
    image_folder
)
```

Loads every STAC Item found within the specified directory.

### Example

```python
sampler = Sampler(
    "Planet_SR"
)
```

---

### sample_point()

```python
sample_point(
    point
)
```

Samples one GroundPoint.

### Returns

```python
GroundPoint
```

### Example

```python
point = sampler.sample_point(
    point
)
```

---

### sample_points()

```python
sample_points(
    points
)
```

Samples multiple GroundPoints.

### Returns

```python
list[GroundPoint]
```

### Example

```python
points = sampler.sample_points(
    points
)
```

---

# 6. Public Workflow

The following workflow represents the recommended usage of ImageValidation.

```python
from imagevalidation.io.json import (
    load_ground_points,
    save_ground_points,
)

from imagevalidation.sampling.sampler import (
    Sampler,
)

# Load ground validation points
points = load_ground_points(
    "ground_truth.json"
)

# Initialize sampler
sampler = Sampler(
    "Planet_SR"
)

# Sample all points
points = sampler.sample_points(
    points
)

# Save results
save_ground_points(
    points,
    "output.json"
)
```

This is the primary public API and is recommended for all applications using ImageValidation.

---

# 7. Design Philosophy

ImageValidation was designed following several software engineering principles.

## Single Responsibility Principle

Each package performs one task.

| Package | Responsibility |
|---------|----------------|
|models|Core data models|
|io|Reading and writing data|
|geometry|Coordinate operations|
|sampling|Raster sampling|

---

## Object-Oriented Processing

Instead of repeatedly passing primitive values (longitude, latitude, raster path, CRS), ImageValidation processes well-defined domain objects.

```
GroundPoint

↓

Tile

↓

Band
```

This improves readability, extensibility, and maintainability.

---

## Layered Architecture

```
Input

↓

Models

↓

Geometry

↓

Sampling

↓

Output
```

Each layer communicates only through well-defined interfaces.

---

## Stable Public API

The following interfaces constitute the stable public API of ImageValidation.

### Models

- GroundPoint
- Tile
- Band

### Input / Output

- load_ground_points()
- save_ground_points()
- read_item()
- discover_items()

### Geometry

- reproject_point()
- point_in_tile()
- find_candidate_tiles()

### Sampling

- sample_band()
- sample_tile()
- Sampler

Applications built using these interfaces should remain compatible across future versions of ImageValidation.

---

# Appendix A – Module Relationships

The internal relationships between modules are illustrated below.

```
Ground Truth JSON
        │
        ▼
load_ground_points()
        │
        ▼
GroundPoint
        │
        ▼
Sampler
        │
        ├──────────────► discover_items()
        │                      │
        │                      ▼
        │                    Tile
        │                      │
        │                      ▼
        │                    Band
        │
        ▼
find_candidate_tiles()
        │
        ▼
sample_tile()
        │
        ▼
GroundPoint.samples
        │
        ▼
save_ground_points()
        │
        ▼
Output JSON
```

This layered design minimizes coupling between modules while maximizing reusability and maintainability.