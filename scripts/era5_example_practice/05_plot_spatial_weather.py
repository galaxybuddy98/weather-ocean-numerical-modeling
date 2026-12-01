from pathlib import Path

import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs

# 원본 ERA5 데이터 불러오기
ds = xr.open_dataset(
    "data/raw/era5_20240701_20240707.nc",
    engine="h5netcdf"
)

# 특정 시간 선택 (한국 시간 오후 3시)
weather = ds.sel(valid_time="2024-07-01T06:00:00")

# 기온 및 풍속 계산
temperature = weather["t2m"] - 273.15

wind_speed = np.sqrt(
    weather["u10"]**2 + weather["v10"]**2
)

# 위도와 경도
lon = weather["longitude"]
lat = weather["latitude"]

# 기온 공간분포도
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
plt.title("ERA5 Temperature - 2024-07-01 15:00 KST")

output_dir = Path("outputs/era5")
output_dir.mkdir(parents=True, exist_ok=True)
plt.savefig(output_dir / "temperature_map.png", dpi=150)
plt.show()
plt.close()

# 풍속 및 바람 벡터 공간분포도
fig = plt.figure(figsize=(10, 8))
ax = plt.axes(projection=ccrs.PlateCarree())

ax.set_extent([124, 132, 33, 39])
ax.coastlines(resolution="50m")

plot = ax.contourf(
    lon,
    lat,
    wind_speed,
    levels=20,
    cmap="viridis",
    transform=ccrs.PlateCarree()
)

# U, V 성분을 화살표로 표현
ax.quiver(
    lon[::2],
    lat[::2],
    weather["u10"].values[::2, ::2],
    weather["v10"].values[::2, ::2],
    transform=ccrs.PlateCarree()
)

plt.colorbar(plot, ax=ax, label="Wind Speed (m/s)")
ax.gridlines(draw_labels=True)
plt.title("ERA5 Wind - 2024-07-01 15:00 KST")

plt.savefig(output_dir / "wind_map.png", dpi=150)
plt.show()
plt.close()

ds.close()
