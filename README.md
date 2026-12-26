# surkhet-hazard-exposure-gis
Rule-based geospatial screening of road and bridge exposure to river proximity and slope hazards in Surkhet District, Nepal (Python, GeoPandas, Rasterio, QGIS)
# surkhet-hazard-exposure-gis

Rule-based geospatial screening of road and bridge exposure to river proximity and slope hazards in Surkhet District, Nepal (Python, GeoPandas, Rasterio, QGIS).

## Overview
This repository provides a reproducible screening workflow to preprocess spatial layers, evaluate infrastructure exposure to terrain and hydro-proximity indicators, classify relative risk tiers, and produce a portfolio-ready map layout.

## Repository Contents
- `01_preprocess_surkhet.py` — Clipping, reprojection, and layer preparation.
- `02_exposure_analysis.py` — Spatial exposure calculations for roads and bridges.
- `03_risk_tiering_and_map.py` — Risk tier assignment and output generation.
- `requirements.txt` — Python dependencies.
- `surkhet_exposure_map.png` — Exported QGIS map layout.

## CRS & Data Notes
- **Projected CRS:** `EPSG:32644` (UTM Zone 44N)
- **Scope:** District-level screening only; replace placeholder/input paths with your local datasets before running.

## Setup & Usage
```bash
pip install -r requirements.txt
python 01_preprocess_surkhet.py
python 02_exposure_analysis.py
python 03_risk_tiering_and_map.py
