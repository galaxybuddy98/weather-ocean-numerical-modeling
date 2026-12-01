import pandas as pd

# 해양기상부이 관측자료 불러오기
path = "data/raw/buoy_202407.csv"

try:
    df = pd.read_csv(path, encoding="cp949")
except UnicodeDecodeError:
    df = pd.read_csv(path, encoding="utf-8-sig")

# 데이터 크기 확인
print("=== 데이터 크기 ===")
print(df.shape)

# 변수명 확인
print("\n=== 변수명 ===")
print(df.columns.tolist())

# 데이터 미리보기
print("\n=== 데이터 미리보기 ===")
print(df.head(10).to_string(index=False))

# 데이터 유형 확인
print("\n=== 데이터 유형 ===")
print(df.dtypes)

# 결측치 확인
print("\n=== 결측치 ===")
print(df.isna().sum())

# 관측소별 데이터 개수
print("\n=== 관측소별 데이터 개수 ===")
print(df.groupby("지점").size())

# 날짜 형식 변환
df["일시"] = pd.to_datetime(df["일시"])

# 관측소별 기간 및 관측 개수
print("\n=== 관측소별 자료 현황 ===")
print(df.groupby("지점")["일시"].agg(
    ["min", "max", "count"]
))

# 중복 데이터 확인
print("\n=== 중복 데이터 개수 ===")
print(df.duplicated(subset=["지점", "일시"]).sum())