import xarray as xr

from seoul_asos import SEOUL_ASOS_LATITUDE, SEOUL_ASOS_LONGITUDE

# ERA5 데이터 불러오기
ds = xr.open_dataset(
    "data/raw/era5_20240701_20240707.nc",
    engine="h5netcdf"
)

# 서울과 가장 가까운 격자점 선택
seoul = ds.sel(
    latitude=SEOUL_ASOS_LATITUDE,
    longitude=SEOUL_ASOS_LONGITUDE,
    method="nearest"
)


df = seoul[["u10", "v10", "t2m"]].to_dataframe()

print(seoul)
print(df.head(10))
