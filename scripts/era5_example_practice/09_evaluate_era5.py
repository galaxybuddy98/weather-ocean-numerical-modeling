from pathlib import Path

import pandas as pd
import numpy as np

# 결합된 데이터 불러오기
df = pd.read_csv(
    "data/processed/era5_asos_merged.csv"
)

# 평가 함수 정의
def evaluate(model, obs):

    error = model - obs

    mae = np.mean(np.abs(error))
    rmse = np.sqrt(np.mean(error**2))
    bias = np.mean(error)
    r = np.corrcoef(model, obs)[0, 1]

    return {
        "MAE": mae,
        "RMSE": rmse,
        "BIAS": bias,
        "R": r
    }

# 기온 평가
temp_nearest = evaluate(
    df["temp_nearest"], df["temp_obs"]
)

temp_linear = evaluate(
    df["temp_linear"], df["temp_obs"]
)

# 풍속 평가
wind_nearest = evaluate(
    df["wind_nearest"], df["wind_obs"]
)

wind_linear = evaluate(
    df["wind_linear"], df["wind_obs"]
)

# 결과 표 생성
results = pd.DataFrame({
    "Temperature_Nearest": temp_nearest,
    "Temperature_Linear": temp_linear,
    "Wind_Nearest": wind_nearest,
    "Wind_Linear": wind_linear
}).T

# 결과 출력
print("=== ERA5 평가 결과 ===")
print(results.round(4))

# 결과 저장
output_dir = Path("outputs/era5")
output_dir.mkdir(parents=True, exist_ok=True)
results.to_csv(output_dir / "evaluation_metrics.csv")
