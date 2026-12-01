from pathlib import Path

import xarray as xr
import numpy as np
import matplotlib.pyplot as plt

# GLORYS12 자료 불러오기
ds = xr.open_dataset(
    "data/raw/glorys12_202407.nc",
    engine="h5netcdf"
)

# 첫 번째 날짜 선택
ocean = ds.isel(time=0)

# 분석할 지점 정의
stations = {
    "Yellow Sea": (37.0, 125.0),
    "East Sea": (37.0, 130.5)
}

# 그래프 영역 2개 생성
fig, axes = plt.subplots(1, 2, figsize=(12, 7))

for name, (lat, lon) in stations.items():

    # 해당 지점의 수심별 자료 추출
    point = ocean.sel(
        latitude=lat,
        longitude=lon,
        method="nearest"
    )

    depth = point["depth"].values
    temperature = point["thetao"].values

    # 수심별 수온 변화량
    delta_temp = np.diff(temperature)

    # 수심 간격 계산
    delta_depth = np.diff(depth)

    # 수온 변화율 계산
    gradient = delta_temp / delta_depth

    # 각 수심 구간의 중간 깊이
    mid_depth = (depth[:-1] + depth[1:]) / 2

    # 가장 급격하게 수온이 감소하는 구간 확인
    if np.any(np.isfinite(gradient)):

        idx = np.nanargmin(gradient)

        print(f"\n=== {name} ===")
        print(f"Latitude: {point.latitude.item():.4f}")
        print(f"Longitude: {point.longitude.item():.4f}")
        print(f"Depth: {mid_depth[idx]:.2f} m")
        print(f"Gradient: {gradient[idx]:.4f} °C/m")

    # 수온 프로파일
    axes[0].plot(
        temperature, depth, label=name
    )

    # 수온 변화율 그래프
    axes[1].plot(
        gradient, mid_depth, label=name
    )

# 첫 번째 그래프 설정
axes[0].invert_yaxis()
axes[0].set_xlabel("Temperature (°C)")
axes[0].set_ylabel("Depth (m)")
axes[0].set_title("Vertical Temperature Profile")
axes[0].legend()
axes[0].grid(alpha=0.3)

# 두 번째 그래프 설정
axes[1].invert_yaxis()
axes[1].set_xlabel("Temperature Gradient (°C/m)")
axes[1].set_ylabel("Depth (m)")
axes[1].set_title("Vertical Temperature Gradient")
axes[1].axvline(0, color="black", linewidth=0.8)
axes[1].legend()
axes[1].grid(alpha=0.3)

plt.tight_layout()
output_dir = Path("outputs/glorys12")
output_dir.mkdir(parents=True, exist_ok=True)
plt.savefig(output_dir / "thermocline_analysis.png", dpi=150)
plt.show()
plt.close()

ds.close()
