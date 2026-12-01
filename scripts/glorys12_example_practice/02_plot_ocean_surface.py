from pathlib import Path

import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs

# GLORYS12 데이터 불러오기
ds = xr.open_dataset(
    "data/raw/glorys12_202407.nc",
    engine="h5netcdf"
)

# 첫 번째 날짜, 가장 얕은 수심층 선택
surface = ds.isel(time=0, depth=0)

print("분석 날짜:", surface["time"].values)
print("분석 수심:", surface["depth"].values)

# 수온 및 염분 추출
temperature = surface["thetao"]
salinity = surface["so"]

# 위도와 경도
lon = surface["longitude"]
lat = surface["latitude"]

# 해수면 수온 분포도
fig = plt.figure(figsize=(10, 8))
ax = plt.axes(projection=ccrs.PlateCarree())

ax.set_extent([124, 132, 33, 39])
ax.coastlines(resolution="50m")

plot = ax.contourf(
    lon,
    lat,
    temperature,
    levels=20,
    cmap="coolwarm",
    transform=ccrs.PlateCarree()
)

plt.colorbar(plot, ax=ax, label="Temperature (°C)")
ax.gridlines(draw_labels=True)
plt.title("GLORYS12 Surface Temperature - 2024-07-01")
output_dir = Path("outputs/glorys12")
output_dir.mkdir(parents=True, exist_ok=True)
plt.savefig(output_dir / "ocean_temperature_map.png", dpi=150)
plt.show()
plt.close()

# 해수면 염분 분포도
fig = plt.figure(figsize=(10, 8))
ax = plt.axes(projection=ccrs.PlateCarree())

ax.set_extent([124, 132, 33, 39])
ax.coastlines(resolution="50m")

plot = ax.contourf(
    lon,
    lat,
    salinity,
    levels=20,
    cmap="viridis",
    transform=ccrs.PlateCarree()
)

plt.colorbar(plot, ax=ax, label="Salinity (PSU)")
ax.gridlines(draw_labels=True)
plt.title("GLORYS12 Surface Salinity - 2024-07-01")
plt.savefig(output_dir / "ocean_salinity_map.png", dpi=150)
plt.show()
plt.close()

ds.close()
