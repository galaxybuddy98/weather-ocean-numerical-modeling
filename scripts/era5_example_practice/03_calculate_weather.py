from pathlib import Path

import xarray as xr
import numpy as np

from seoul_asos import SEOUL_ASOS_LATITUDE, SEOUL_ASOS_LONGITUDE

# 원본 데이터 불러오기
ds = xr.open_dataset(
    "data/raw/era5_20240701_20240707.nc",
    engine="h5netcdf"
)

# 서울 인근 격자점 추출
seoul = ds.sel(
    latitude=SEOUL_ASOS_LATITUDE,
    longitude=SEOUL_ASOS_LONGITUDE,
    method="nearest"
)

# 풍속 계산
seoul["wind_speed"] = np.sqrt(
    seoul["u10"]**2 + seoul["v10"]**2
)

# 풍향 계산
seoul["wind_direction"] = (
    180 + np.degrees(
        np.arctan2(seoul["u10"], seoul["v10"])
    )
) % 360

# 무풍일 때 풍향은 정의되지 않음
seoul["wind_direction"] = seoul["wind_direction"].where(
    seoul["wind_speed"] > 0
)

# 기온 단위 변환
seoul["temperature_c"] = seoul["t2m"] - 273.15

# 데이터프레임 변환
df = seoul.to_dataframe()

# 필요한 변수만 선택
df = df[[
    "u10",
    "v10",
    "wind_speed",
    "wind_direction",
    "temperature_c"
]]

# 결과 출력
print(df.head(10).round(2))

# CSV 파일 저장
processed_dir = Path("data/processed")
processed_dir.mkdir(parents=True, exist_ok=True)
df.to_csv(processed_dir / "seoul_weather.csv")

ds.close()
