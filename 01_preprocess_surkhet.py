from pathlib import Path
import geopandas as gpd
import rasterio
from rasterio.mask import mask
from rasterio.warp import Resampling, calculate_default_transform, reproject

raw_dir = Path("data/raw")
out_dir = Path("data/processed")
out_dir.mkdir(parents=True, exist_ok=True)

boundary = gpd.read_file(raw_dir / "surkhet.gpkg").to_crs(32644)

for name in ["roads", "rivers", "bridges"]:
  gdf = gpd.read_file(raw_dir / f"{name}.gpkg").to_crs(32644)
  clipped = gpd.clip(gdf, boundary)
  out_path = out_dir / f"{name}_surkhet.gpkg"
  clipped.to_file(out_path, driver="GPKG")
  print(f"Saved {out_path} ({len(clipped)} features)")

dem_raw = raw_dir / "dem_glo30.tif"
dem_utm = out_dir / "dem_32644_temp.tif"
dem_out = out_dir / "dem_surkhet_32644.tif"

dst_crs = "EPSG:32644"
with rasterio.open(dem_raw) as src:
  transform, width, height = calculate_default_transform(
      src.crs, dst_crs, src.width, src.height, *src.bounds
  )
  meta = src.meta.copy()
  meta.update({
      "crs": dst_crs,
      "transform": transform,
      "width": width,
      "height": height,
      "compress": "lzw",
  })
  with rasterio.open(dem_utm, "w", **meta) as dst:
    for i in range(1, src.count + 1):
      reproject(
          source=rasterio.band(src, i),
          destination=rasterio.band(dst, i),
          src_transform=src.transform,
          src_crs=src.crs,
          dst_transform=transform,
          dst_crs=dst_crs,
          resampling=Resampling.bilinear,
      )

with rasterio.open(dem_utm) as src:
  geoms = [geom.__geo_interface__ for geom in boundary.geometry]
  out_img, out_transform = mask(src, geoms, crop=True, nodata=-9999)
  out_meta = src.meta.copy()
  out_meta.update({
      "height": out_img.shape[1],
      "width": out_img.shape[2],
      "transform": out_transform,
      "nodata": -9999,
      "compress": "lzw",
  })
  with rasterio.open(dem_out, "w", **out_meta) as dst:
    dst.write(out_img)

dem_utm.unlink(missing_ok=True)
print(f"Saved {dem_out}")
