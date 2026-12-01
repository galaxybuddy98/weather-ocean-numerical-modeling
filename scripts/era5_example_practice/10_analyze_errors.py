from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv(
    "data/processed/era5_asos_merged.csv",
    parse_dates=["time_kst"]
)

# 시간별 오차 계산
df["temp_error"] = (
    df["temp_nearest"] - df["temp_obs"]
)

df["wind_error"] = (
    df["wind_nearest"] - df["wind_obs"]
)

# 한국 시간 기준 시간대 추출
df["hour"] = df["time_kst"].dt.hour

# 시간대별 평균 오차 계산
hourly_bias = df.groupby("hour")[
    ["temp_error", "wind_error"]
].mean()

print("=== 시간대별 평균 오차 ===")
print(hourly_bias.round(3))

# 기온 오차 시각화
plt.figure(figsize=(10, 4))
plt.bar(hourly_bias.index, hourly_bias["temp_error"])
plt.axhline(0, color="black")
plt.xticks(range(24))
plt.xlabel("Hour (KST)")
plt.ylabel("Temperature Bias (°C)")
plt.title("Hourly Temperature Bias")
plt.tight_layout()
output_dir = Path("outputs/era5")
output_dir.mkdir(parents=True, exist_ok=True)
plt.savefig(output_dir / "hourly_temperature_bias.png")
plt.show()
plt.close()

# 풍속 오차 시각화
plt.figure(figsize=(10, 4))
plt.bar(hourly_bias.index, hourly_bias["wind_error"])
plt.axhline(0, color="black")
plt.xticks(range(24))
plt.xlabel("Hour (KST)")
plt.ylabel("Wind Speed Bias (m/s)")
plt.title("Hourly Wind Speed Bias")
plt.tight_layout()
plt.savefig(output_dir / "hourly_wind_bias.png")
plt.show()
plt.close()
