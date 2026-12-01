from pathlib import Path

import xarray as xr
import numpy as np
import pandas as pd

from seoul_asos import SEOUL_ASOS_LATITUDE, SEOUL_ASOS_LONGITUDE

# ERA5 원본 데이터 불러오기
ds = xr.open_dataset(
    "data/raw/era5_20240701_20240707.nc",
    engine="h5netcdf"
)

# 1. 최근접 격자점 추출
nearest = ds.sel(
    latitude=SEOUL_ASOS_LATITUDE,
    longitude=SEOUL_ASOS_LONGITUDE,
    method="nearest"
)

# 2. 공간 보간
linear = ds.interp(
    latitude=SEOUL_ASOS_LATITUDE,
    longitude=SEOUL_ASOS_LONGITUDE,
    method="linear"
)

# 3. 두 방식의 기온 및 풍속 비교
df = pd.DataFrame({
    "time": ds["valid_time"].values,

    "temp_nearest":
        nearest["t2m"].values - 273.15,

    "temp_linear":
        linear["t2m"].values - 273.15,

    "wind_nearest":
        np.hypot(nearest["u10"], nearest["v10"]).values,

    "wind_linear":
        np.hypot(linear["u10"], linear["v10"]).values
})

# 4. 두 방식의 차이 계산
df["temp_diff"] = (
    df["temp_linear"] - df["temp_nearest"]
)

df["wind_diff"] = (
    df["wind_linear"] - df["wind_nearest"]
)

# 5. 결과 출력
print(df.head(10).to_string(index=False))

print("\n=== 평균 절대 차이 ===")
print(df[["temp_diff", "wind_diff"]].abs().mean())

# 6. 결과 저장
processed_dir = Path("data/processed")
processed_dir.mkdir(parents=True, exist_ok=True)
df.to_csv(
    processed_dir / "interpolation_comparison.csv",
    index=False
)

ds.close()
