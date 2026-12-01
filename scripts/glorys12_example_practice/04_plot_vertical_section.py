from pathlib import Path

import xarray as xr
import matplotlib.pyplot as plt

# 데이터 불러오기
ds = xr.open_dataset(
    "data/raw/glorys12_202407.nc",
    engine="h5netcdf"
)

# 첫 번째 날짜 선택
ocean = ds.isel(time=0)

# 북위 37도에 가장 가까운 위도 선택
section = ocean.sel(
    latitude=37.0,
    method="nearest"
)

# 수온, 경도, 수심 추출
temperature = section["thetao"]
lon = section["longitude"]
depth = section["depth"]

# 선택된 자료 확인
print("선택된 위도:", section["latitude"].values)
print(temperature)

# 수직 단면도 작성
fig, ax = plt.subplots(figsize=(12, 6))

plot = ax.contourf(
    lon,
    depth,
    temperature.transpose("depth", "longitude"),
    levels=20,
    cmap="coolwarm"
)

# 수심이 아래로 증가하도록 Y축 반전
ax.invert_yaxis()

plt.colorbar(plot, ax=ax, label="Temperature (°C)")

ax.set_xlabel("Longitude (°E)")
ax.set_ylabel("Depth (m)")
ax.set_title("GLORYS12 Temperature Section - 37°N")

plt.tight_layout()
output_dir = Path("outputs/glorys12")
output_dir.mkdir(parents=True, exist_ok=True)
plt.savefig(output_dir / "ocean_vertical_temperature.png", dpi=150)
plt.show()
plt.close()

ds.close()
