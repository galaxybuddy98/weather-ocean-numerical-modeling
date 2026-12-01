from pathlib import Path

import pandas as pd

# 관측자료 불러오기
path = "data/raw/buoy_202407.csv"

try:
    df = pd.read_csv(path, encoding="cp949")
except UnicodeDecodeError:
    df = pd.read_csv(path, encoding="utf-8-sig")

# 변수명 변경
df = df.rename(columns={
    "지점": "station_id",
    "일시": "time_kst",
    "수온(°C)": "temp_obs"
})

# 관측소 이름 추가
station_names = {
    22105: "East Sea",
    22108: "Oeyeondo"
}

df["station_name"] = df["station_id"].map(station_names)

# 시간대 변환 (KST → UTC)
df["time_kst"] = pd.to_datetime(df["time_kst"])

df["time_utc"] = (
    df["time_kst"] - pd.Timedelta(hours=9)
)

# 날짜 추출
df["date"] = df["time_utc"].dt.floor("D")

# 2024년 7월 자료만 선택
df = df[
    (df["date"] >= "2024-07-01") &
    (df["date"] < "2024-08-01")
]

# 관측소별, 날짜별 일평균 수온 계산
daily = df.groupby([
    "station_id", "station_name", "date"
]).agg(
    temp_obs=("temp_obs", "mean"),
    obs_count=("temp_obs", "count")
).reset_index()

# 관측자료 확보율 계산
daily["coverage"] = daily["obs_count"] / 24

# 관측값이 18개 이상인 날짜만 선택
valid_daily = daily[daily["obs_count"] >= 18].copy()

# 결과 확인
print("=== 일평균 수온 ===")
print(valid_daily.head(10).to_string(index=False))

print("\n=== 제외된 날짜 ===")
print(daily[daily["obs_count"] < 18])

print("\n=== 관측소별 유효 일수 ===")
print(valid_daily.groupby("station_name").size())

# 결과 저장
processed_dir = Path("data/processed")
processed_dir.mkdir(parents=True, exist_ok=True)
valid_daily.to_csv(
    processed_dir / "buoy_daily_202407.csv",
    index=False
)
