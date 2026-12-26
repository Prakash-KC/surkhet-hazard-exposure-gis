
from pathlib import Path
import geopandas as gpd
import matplotlib.pyplot as plt
import rasterio

out_dir = Path("data/outputs")
proc_dir = Path("data/processed")

bridges = gpd.read_file(out_dir / "bridges_exposure.gpkg")
roads = gpd.read_file(out_dir / "roads_exposure.gpkg")
boundary = gpd.read_file(proc_dir / "surkhet_surkhet.gpkg") if (proc_dir / "surkhet_surkhet.gpkg").exists() else gpd.read_file("data/raw/surkhet.gpkg").to_crs(32644)

# Composite exposure tier for bridges
bridges["risk_tier"] = "Low"
bridges.loc[bridges["river_500m"] == True, "risk_tier"] = "Moderate"
bridges.loc[bridges["river_100m"] == True, "risk_tier"] = "High"

# Composite exposure tier for roads
roads["risk_tier"] = "Low"
roads.loc[(roads["river_500m"] == True) | (roads["steep_25deg"] == True), "risk_tier"] = "Moderate"
roads.loc[(roads["river_100m"] == True) & (roads["steep_25deg"] == True), "risk_tier"] = "High"
roads.loc[roads["river_100m"] == True, "risk_tier"] = "High"

print("=== Bridge Risk Tiers ===")
print(bridges["risk_tier"].value_counts())
print("\n=== Road Risk Tiers ===")
print(roads["risk_tier"].value_counts())

bridges.to_file(out_dir / "bridges_risk_tiered.gpkg", driver="GPKG")
roads.to_file(out_dir / "roads_risk_tiered.gpkg", driver="GPKG")

# Portfolio PNG map
fig, ax = plt.subplots(figsize=(10, 8), dpi=200)
with rasterio.open(out_dir / "slope_deg_32644.tif") as src:
  slope = src.read(1, masked=True)
  extent = [src.bounds.left, src.bounds.right, src.bounds.bottom, src.bounds.top]
  im = ax.imshow(slope, extent=extent, cmap="YlOrBr", vmin=0, vmax=45)
  plt.colorbar(im, ax=ax, shrink=0.75, label="Slope (degrees)")

boundary.boundary.plot(ax=ax, color="black", linewidth=1.2)
roads[roads["risk_tier"] == "Moderate"].plot(ax=ax, color="#3b82f6", linewidth=0.4, alpha=0.6, label="Roads (Mod)")
roads[roads["risk_tier"] == "High"].plot(ax=ax, color="#dc2626", linewidth=0.9, alpha=0.85, label="Roads (High)")
bridges.plot(ax=ax, color="#111827", markersize=10, zorder=5, label="Bridges")

ax.set_title("Surkhet Infrastructure Hazard Exposure (EPSG:32644)")
ax.set_xlabel("Easting (m)")
ax.set_ylabel("Northing (m)")
ax.legend(loc="lower left")
plt.tight_layout()
map_path = out_dir / "surkhet_exposure_map.png"
plt.savefig(map_path)
print(f"\nSaved {map_path}")