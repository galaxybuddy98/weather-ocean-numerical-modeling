from pathlib import Path

import pandas as pd

# 1. ERA5 데이터 불러오기
era5 = pd.read_csv(
    "data/processed/interpolation_comparison.csv",
    parse_dates=["time"]
)

# UTC를 KST로 변환
era5["time_kst"] = era5["time"] + pd.Timedelta(hours=9)

# 2. ASOS 관측자료 불러오기
path = "data/raw/asos_seoul_20240701_20240708.csv"

try:
    asos = pd.read_csv(path, encoding="cp949")
except UnicodeDecodeError:
    asos = pd.read_csv(path, encoding="utf-8-sig")

# 서울 관측소 선택
asos = asos[asos["지점"] == 108].copy()

# 3. 변수명 변경
asos = asos.rename(columns={
    "일시": "time_kst",
    "기온(°C)": "temp_obs",
    "풍속(m/s)": "wind_obs",
    "풍향(16방위)": "direction_obs"
})

# 문자열을 날짜·시간 형식으로 변환
asos["time_kst"] = pd.to_datetime(asos["time_kst"])

# 필요한 변수 선택
asos = asos[[
    "time_kst",
    "temp_obs",
    "wind_obs",
    "direction_obs",
    "기온 QC플래그",
    "풍속 QC플래그",
    "풍향 QC플래그"
]]

# 4. 시간 기준으로 데이터 결합
merged = pd.merge(
    era5,
    asos,
    on="time_kst",
    how="inner",
    validate="one_to_one"
)

# 5. 결합 결과 확인
print("=== 데이터 개수 ===")
print("ERA5:", len(era5))
print("ASOS:", len(asos))
print("결합 결과:", len(merged))

print("\n=== 결합 기간 ===")
print(merged["time_kst"].min())
print(merged["time_kst"].max())

print("\n=== 결합 데이터 ===")
print(merged[[
    "time_kst",
    "temp_nearest",
    "temp_linear",
    "temp_obs",
    "wind_nearest",
    "wind_linear",
    "wind_obs"
]].head(10).round(3).to_string(index=False))

print("\n=== 결측치 확인 ===")
print(merged.isna().sum())

# 6. 결과 저장
processed_dir = Path("data/processed")
processed_dir.mkdir(parents=True, exist_ok=True)
merged.to_csv(
    processed_dir / "era5_asos_merged.csv",
    index=False,
    encoding="utf-8-sig"
)
