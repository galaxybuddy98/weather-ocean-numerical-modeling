import pandas as pd

# 기상청 ASOS 관측자료 불러오기
path = "data/raw/asos_seoul_20240701_20240708.csv"

try:
    df = pd.read_csv(path, encoding="cp949")
except UnicodeDecodeError:
    df = pd.read_csv(path, encoding="utf-8-sig")

# 데이터 크기
print("=== 데이터 크기 ===")
print(df.shape)

# 변수명 확인
print("\n=== 변수명 ===")
print(df.columns.tolist())

# 실제 데이터 확인
print("\n=== 데이터 미리보기 ===")
print(df.head(10).to_string(index=False))

# 데이터 유형 확인
print("\n=== 데이터 유형 ===")
print(df.dtypes)

# 결측치 확인
print("\n=== 결측치 개수 ===")
print(df.isna().sum())