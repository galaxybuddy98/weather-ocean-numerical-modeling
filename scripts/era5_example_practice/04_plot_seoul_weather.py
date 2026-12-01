from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

# 전처리된 CSV 파일 불러오기
df = pd.read_csv(
    "data/processed/seoul_weather.csv",
    parse_dates=["valid_time"]
)

# UTC를 한국 시간(KST)으로 변환
df["time_kst"] = df["valid_time"] + pd.Timedelta(hours=9)

# 기온 그래프
plt.figure(figsize=(12, 4))

plt.plot(df["time_kst"], df["temperature_c"], color="red")

plt.title("Seoul Temperature (ERA5)")
plt.xlabel("Time (KST)")
plt.ylabel("Temperature (°C)")
plt.grid(alpha=0.3)
plt.tight_layout()

output_dir = Path("outputs/era5")
output_dir.mkdir(parents=True, exist_ok=True)
plt.savefig(output_dir / "seoul_temperature.png", dpi=150)
plt.show()
plt.close()

# 풍속 그래프
plt.figure(figsize=(12, 4))

plt.plot(df["time_kst"], df["wind_speed"], color="blue")

plt.title("Seoul Wind Speed (ERA5)")
plt.xlabel("Time (KST)")
plt.ylabel("Wind Speed (m/s)")
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(output_dir / "seoul_wind_speed.png", dpi=150)
plt.show()
plt.close()
