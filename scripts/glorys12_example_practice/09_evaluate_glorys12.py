from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# 결합 자료 불러오기
df = pd.read_csv(
    "data/processed/glorys12_buoy_merged.csv",
    parse_dates=["date"]
)

results = []
output_dir = Path("outputs/glorys12")
output_dir.mkdir(parents=True, exist_ok=True)

# 관측소별 평가
for station, group in df.groupby("station_name"):

    group = group.sort_values("date")

    obs = group["temp_obs"]

    for method in ["temp_nearest", "temp_linear"]:

        model = group[method]

        # 오차 계산
        error = model - obs

        mae = np.mean(np.abs(error))
        rmse = np.sqrt(np.mean(error ** 2))
        bias = np.mean(error)
        r = model.corr(obs)

        results.append({
            "Station": station,
            "Method": method,
            "N": len(group),
            "MAE": mae,
            "RMSE": rmse,
            "BIAS": bias,
            "R": r
        })

    # 관측소별 시계열 그래프
    fig, ax = plt.subplots(figsize=(12, 5))

    ax.plot(
        group["date"], obs,
        label="Observation",
        color="black"
    )

    ax.plot(
        group["date"], group["temp_nearest"],
        label="Nearest"
    )

    ax.plot(
        group["date"], group["temp_linear"],
        label="Linear",
        linestyle="--"
    )

    ax.set_xlabel("Date (UTC)")
    ax.set_ylabel("Temperature (°C)")
    ax.set_title(f"GLORYS12 vs Buoy - {station}")
    ax.legend()
    ax.grid(alpha=0.3)

    fig.autofmt_xdate()
    plt.tight_layout()

    plt.savefig(
        output_dir / f"glorys12_{station}_comparison.png",
        dpi=150
    )

    plt.show()
    plt.close(fig)

# 평가 결과 정리
metrics = pd.DataFrame(results)

print("\n=== GLORYS12 평가 결과 ===")
print(metrics.round(4).to_string(index=False))

# 평가 결과 저장
processed_dir = Path("data/processed")
processed_dir.mkdir(parents=True, exist_ok=True)
metrics.to_csv(
    processed_dir / "glorys12_evaluation.csv",
    index=False
)
