from pathlib import Path
import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import rasterize

proc_dir = Path("data/processed")
out_dir = Path("data/outputs")
out_dir.mkdir(parents=True, exist_ok=True)

dem_path = proc_dir / "dem_surkhet_32644.tif"
roads = gpd.read_file(proc_dir / "roads_surkhet.gpkg")
rivers = gpd.read_file(proc_dir / "rivers_surkhet.gpkg")
bridges = gpd.read_file(proc_dir / "bridges_surkhet.gpkg")

# 1. Slope in degrees from DEM
with rasterio.open(dem_path) as src:
  dem = src.read(1, masked=True).astype("float64")
  res_x, res_y = src.res
  profile = src.profile.copy()

dz_dy, dz_dx = np.gradient(dem.filled(np.nan), res_y, res_x)
slope_deg = np.degrees(np.arctan(np.hypot(dz_dx, dz_dy))).astype("float32")
slope_deg = np.where(np.isnan(slope_deg), -9999.0, slope_deg)

profile.update(dtype="float32", nodata=-9999.0, compress="lzw")
slope_path = out_dir / "slope_deg_32644.tif"
with rasterio.open(slope_path, "w", **profile) as dst:
  dst.write(slope_deg, 1)

# 2. River buffer zones (100 m high, 500 m moderate)
buf_100 = rivers.copy()
buf_100["geometry"] = rivers.geometry.buffer(100)
buf_100_union = buf_100.union_all()

buf_500 = rivers.copy()
buf_500["geometry"] = rivers.geometry.buffer(500)
buf_500_union = buf_500.union_all()

# 3. Bridge & road exposure flags
bridges["river_100m"] = bridges.intersects(buf_100_union)
bridges["river_500m"] = bridges.intersects(buf_500_union)
roads["river_100m"] = roads.intersects(buf_100_union)
roads["river_500m"] = roads.intersects(buf_500_union)

# Sample max slope along each road (via rasterized steep-slope mask >= 25 deg)
with rasterio.open(slope_path) as src:
  slope_arr = src.read(1)
  steep_mask = (slope_arr >= 25.0) & (slope_arr != -9999.0)
  transform = src.transform
  shape = src.shape

roads["steep_25deg"] = False
for idx, geom in enumerate(roads.geometry):
  if geom is None or geom.is_empty:
    continue
  mask_r = rasterize(
      [(geom, 1)],
      out_shape=shape,
      transform=transform,
      fill=0,
      dtype="uint8",
  )
  if np.any(steep_mask & (mask_r == 1)):
    roads.at[idx, "steep_25deg"] = True

bridges.to_file(out_dir / "bridges_exposure.gpkg", driver="GPKG")
roads.to_file(out_dir / "roads_exposure.gpkg", driver="GPKG")

print(f"Bridges within 100m river buffer: {int(bridges['river_100m'].sum())}")
print(f"Bridges within 500m river buffer: {int(bridges['river_500m'].sum())}")
print(f"Roads within 100m river buffer:   {int(roads['river_100m'].sum())}")
print(f"Roads on steep slopes (>=25 deg):  {int(roads['steep_25deg'].sum())}")