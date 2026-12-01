import xarray as xr

# GLORYS12 해양 재분석자료 불러오기
ds = xr.open_dataset(
    "data/raw/glorys12_202407.nc",
    engine="h5netcdf"
)

# 전체 데이터 구조
print("=== 데이터 구조 ===")
print(ds)

# 변수 확인
print("\n=== 변수 ===")
print(ds.data_vars)

# 차원 확인
print("\n=== 차원 ===")
print(ds.sizes)

# 수심 확인
print("\n=== 수심별 계산층 (m) ===")
print(ds["depth"].values)

# 변수별 단위 확인
print("\n=== 변수별 단위 ===")
for var in ds.data_vars:
    print(var, ds[var].attrs.get("units", "Unknown"))

ds.close()