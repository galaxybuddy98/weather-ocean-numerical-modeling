import xarray as xr

# NetCDF 파일 불러오기
ds = xr.open_dataset(
    "data/raw/era5_20240701_20240707.nc",
    engine="h5netcdf"
)

# 전체 데이터 구조 확인
print("=== 데이터 구조 ===")
print(ds)

# 데이터 변수 확인
print("\n=== 변수 ===")
print(ds.data_vars)

# 차원 확인
print("\n=== 차원 ===")
print(ds.sizes)

# 좌표 확인
print("\n=== 좌표 ===")
print(ds.coords)