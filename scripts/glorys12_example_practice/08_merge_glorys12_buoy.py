from pathlib import Path

import xarray as xr
import pandas as pd

# GLORYS12 자료 불러오기
ds = xr.open_dataset(
    "data/raw/glorys12_202407.nc",
    engine="h5netcdf"
)

# 가장 얕은 수심층 선택
surface = ds.isel(depth=0)

# 부이 일평균 관측자료 불러오기
buoy = pd.read_csv(
    "data/processed/buoy_daily_202407.csv",
    parse_dates=["date"]
)

# 관측소별 위도, 경도
stations = {
    22105: (37.4806, 129.9500),
    22108: (36.2500, 125.7500)
}

# 결과를 저장할 리스트
results = []

for station_id, (lat, lon) in stations.items():

    # 최근접 격자점 추출
    nearest = surface["thetao"].sel(
        latitude=lat,
        longitude=lon,
        method="nearest"
    )

    # 공간 보간
    linear = surface["thetao"].interp(
        latitude=lat,
        longitude=lon,
        method="linear"
    )

    print(f"\n=== 관측소 {station_id} ===")
    print("선택 위도:", nearest.latitude.item())
    print("선택 경도:", nearest.longitude.item())
    print("선택 수심:", surface.depth.item())
    print("모델 최초 시각:", surface.time.values[0])

    # 모델 결과를 데이터프레임으로 변환
    model = pd.DataFrame({
        "date": pd.to_datetime(
            surface["time"].values
        ).normalize(),

        "temp_nearest": nearest.values,
        "temp_linear": linear.values
    })

    # 해당 관측소의 관측자료 선택
    obs = buoy[
        buoy["station_id"] == station_id
    ].copy()

    # 날짜 기준 결합
    merged = pd.merge(
        model,
        obs,
        on="date",
        how="inner",
        validate="one_to_one"
    )

    results.append(merged)

# 두 관측소의 결과 합치기
final = pd.concat(
    results,
    ignore_index=True
)

# 결과 확인
print("\n=== 결합 결과 ===")
print(final.head(10).to_string(index=False))

print("\n=== 관측소별 결합 개수 ===")
print(final.groupby("station_name").size())

print("\n=== 결측치 확인 ===")
print(final.isna().sum())

# 결과 저장
processed_dir = Path("data/processed")
processed_dir.mkdir(parents=True, exist_ok=True)
final.to_csv(
    processed_dir / "glorys12_buoy_merged.csv",
    index=False
)

ds.close()
