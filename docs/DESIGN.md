# ImageValidation Design Document

Version 1.0

---

# Table of Contents

1. Introduction
2. Design Goals
3. Overall Architecture
4. Core Data Models
5. Processing Pipeline
6. Module Responsibilities
7. Data Flow
8. Design Decisions
9. Future Extensions

---

# 1. Introduction

ImageValidation is a modular Python framework designed to extract multispectral satellite image values at known ground validation locations. Unlike one-off scripts that are tightly coupled to a particular satellite sensor or dataset, ImageValidation separates data representation, metadata parsing, spatial processing, and raster sampling into independent modules.

The framework was developed around two guiding principles:

- **Modularity** – each component should have a single responsibility.
- **Extensibility** – new sensors, bands, and validation workflows should require minimal changes to the existing codebase.

The framework currently supports satellite imagery organized as STAC (SpatioTemporal Asset Catalog) Items, where each spectral band is stored as an individual GeoTIFF and described through STAC metadata.

---

# 2. Design Goals

The following design goals guided the development of ImageValidation.

## 2.1 Sensor Independence

The framework should not be tied to a specific satellite sensor.

Instead of hardcoding

```
Blue
Green
Red
NIR
```

the framework discovers available bands directly from the STAC metadata.

---

## 2.2 Reusability

Every module should be reusable in other applications.

For example,

- JSON reading should not depend on raster sampling.
- Raster sampling should not depend on file formats.
- Coordinate transformation should not depend on JSON.

---

## 2.3 Maintainability

A modification in one module should have minimal impact on the rest of the framework.

For example,

changing

```
JSON
```

to

```
CSV
```

should only affect the Input/Output layer.

---

## 2.4 Separation of Concerns

Each module performs one task only.

Examples

| Module | Responsibility |
|---------|----------------|
|models|Represent data|
|io|Read and write files|
|geometry|Spatial computations|
|sampling|Raster extraction|

---

# 3. Overall Architecture

The framework follows a layered architecture.

```
Ground Truth Data

↓

Input / Output

↓

Core Data Models

↓

Geometry

↓

Raster Sampling

↓

Output
```

Each layer communicates only with the adjacent layer.

This minimizes coupling and improves maintainability.

---

# 4. Core Data Models

The framework revolves around three domain objects.

```
GroundPoint

↓

Tile

↓

Band
```

Every processing step creates or operates on one or more of these objects.

---

## GroundPoint

Represents one ground validation point.

Contains

- unique identifier
- coordinates
- user attributes
- sampled raster values

The GroundPoint object flows throughout the entire framework.

---

## Tile

Represents one STAC Item.

Contains

- image geometry
- coordinate reference system
- acquisition time
- raster bands

The Tile object abstracts a satellite image regardless of sensor.

---

## Band

Represents one raster band.

Contains

- raster filename
- scale
- offset
- wavelength
- metadata

The Band object isolates raster-specific information from the Tile.

---

# 5. Processing Pipeline

The sampling pipeline consists of six major stages.

```
Ground Truth JSON

↓

GroundPoint Objects

↓

Discover STAC Items

↓

Find Candidate Tiles

↓

Sample Raster Bands

↓

Output JSON
```

---

## Stage 1

Ground truth points are read from JSON and converted into GroundPoint objects.

---

## Stage 2

STAC metadata are parsed into Tile objects.

Each Tile contains multiple Band objects.

---

## Stage 3

Every GroundPoint is compared against every Tile footprint.

Only intersecting Tiles proceed to raster sampling.

---

## Stage 4

GroundPoints are reprojected into the raster CRS.

This occurs only during raster sampling.

STAC geometry remains in WGS84.

---

## Stage 5

Every available raster band is sampled.

Scale and offset values are automatically applied.

---

## Stage 6

If multiple Tiles overlap the GroundPoint,

ImageValidation

- samples every Tile
- averages every spectral band
- records contributing Tile identifiers

---

# 6. Module Responsibilities

```
scripts/
```

Contains executable utility scripts.

Examples

- CSV → JSON
- Sampling
- JSON → CSV

---

```
models/
```

Contains only data models.

No file reading.

No raster sampling.

No geometry.

---

```
io/
```

Responsible for

- reading JSON
- writing JSON
- parsing STAC metadata

No spatial processing.

---

```
geometry/
```

Responsible for

- CRS transformations
- spatial intersection
- candidate Tile selection

No raster access.

---

```
sampling/
```

Responsible for

- raster access
- pixel extraction
- overlap handling

No file parsing.

---

# 7. Data Flow

The complete data flow is shown below.

```
Validation CSV

↓

jsontransform.py

↓

Ground Truth JSON

↓

load_ground_points()

↓

GroundPoint

↓

Sampler

↓

find_candidate_tiles()

↓

sample_tile()

↓

GroundPoint.samples

↓

save_ground_points()

↓

Output JSON

↓

json_to_csv.py

↓

CSV
```

The framework processes objects rather than files once the data have been loaded.

---

# 8. Design Decisions

## Why GroundPoint Objects?

Passing

```
longitude

latitude

attributes
```

between functions quickly becomes difficult to maintain.

GroundPoint encapsulates all point-related information into a single object.

---

## Why Tile Objects?

The Tile represents an image independently of its storage format.

Sampling modules never need to know how the Tile was created.

---

## Why Band Objects?

Satellite products differ greatly in

- band names
- wavelengths
- scaling factors

The Band object provides a consistent abstraction.

---

## Why STAC?

STAC separates metadata from raster data.

This enables ImageValidation to

- automatically discover raster bands
- support multiple sensors
- avoid sensor-specific code

---

## Why a Layered Architecture?

A layered architecture minimizes coupling.

For example,

changing

```
Ground Truth JSON
```

to

```
Database
```

would only require changes to the Input/Output layer.

The sampling engine would remain unchanged.

---

## Why Average Overlapping Tiles?

Many satellite products contain overlapping image footprints.

Selecting the first Tile introduces arbitrary bias.

Instead,

ImageValidation

- samples every overlapping Tile
- averages spectral values
- records contributing Tile IDs

This provides a deterministic and reproducible sampling strategy.

---

# 9. Future Extensions

The current framework provides the foundation for additional validation modules.

Potential extensions include

## Validation Metrics

- RMSE
- MAE
- Bias
- Correlation
- R²

---

## Spectral Metrics

- Spectral Angle Mapper (SAM)
- Euclidean Distance
- Spectral Information Divergence

---

## Visualization

- Scatter plots
- Spectral profiles
- Histograms
- Residual plots

---

## Reporting

Automatic generation of

- CSV reports
- Excel reports
- PDF summaries

---

## Multi-temporal Analysis

Support for

- repeated observations
- temporal aggregation
- seasonal comparison

---

## Additional Sensors

Future versions can support additional STAC-compliant products without changing the core architecture.

Examples include

- Landsat
- Sentinel-2
- PlanetScope
- GRUS
- WorldView
- Pleiades Neo

---

# Summary

ImageValidation is built around a small set of domain objects (`GroundPoint`, `Tile`, and `Band`) and a layered architecture that separates data representation, metadata parsing, geometry operations, and raster sampling. This separation minimizes coupling, improves maintainability, and allows the framework to evolve independently in each layer.

By adopting the STAC specification and an object-oriented design, the framework provides a reusable foundation for satellite image validation workflows while remaining flexible enough to support new sensors, additional spectral products, and future validation methodologies.