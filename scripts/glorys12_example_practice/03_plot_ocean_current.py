from pathlib import Path

import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs

# 데이터 불러오기
ds = xr.open_dataset(
    "data/raw/glorys12_202407.nc",
    engine="h5netcdf"
)

# 첫 번째 날짜와 표층 선택
surface = ds.isel(time=0, depth=0)

# 해류 벡터 성분
u = surface["uo"]
v = surface["vo"]

# 유속 계산
current_speed = np.sqrt(u**2 + v**2)

lon = surface["longitude"]
lat = surface["latitude"]

# 지도 생성
fig = plt.figure(figsize=(10, 8))
ax = plt.axes(projection=ccrs.PlateCarree())

ax.set_extent([124, 132, 33, 39])
ax.coastlines(resolution="10m")

# 유속 공간분포
plot = ax.contourf(
    lon,
    lat,
    current_speed,
    levels=20,
    cmap="viridis",
    transform=ccrs.PlateCarree()
)

# 해류 벡터 표시
ax.quiver(
    lon[::4],
    lat[::4],
    u.values[::4, ::4],
    v.values[::4, ::4],
    transform=ccrs.PlateCarree()
)

plt.colorbar(plot, ax=ax, label="Current Speed (m/s)")
ax.gridlines(draw_labels=True)

plt.title("GLORYS12 Surface Current - 2024-07-01")
output_dir = Path("outputs/glorys12")
output_dir.mkdir(parents=True, exist_ok=True)
plt.savefig(output_dir / "ocean_current_map.png", dpi=150)

plt.show()
plt.close()

ds.close()
