# 실습 미션 2: 데이터 건강검진과 검산용 집계 (화면이 아니라 터미널에 출력하는 연습 파일)
import pandas as pd  # 표 데이터를 다루는 라이브러리

df = pd.read_csv("sales_sample.csv", encoding="utf-8-sig")  # CSV 읽기, 한글 깨짐 방지
df["date"] = pd.to_datetime(df["date"])  # 글자로 된 날짜를 진짜 날짜로 바꾸기

# ---------- 1. 데이터 건강검진 ----------
print("=== 데이터 건강검진 ===")
print("행 수, 열 수:", df.shape)  # (행 개수, 열 개수)
print("\n[열 이름과 자료형]")
print(df.dtypes)  # sales·quantity가 int64(숫자)여야 합계를 낼 수 있다
print("\n[빈 칸 개수]")
print(df.isna().sum())  # 0이면 빈 칸 없음
print("\n[앞 5줄]")
print(df.head())

# ---------- 2. 화면에 보여 줄 집계 2개 ----------
print("\n=== 집계 1: 월별 매출 합계 (화면의 선 그래프) ===")
monthly = df.groupby(df["date"].dt.strftime("%Y-%m"))["sales"].sum()
print(monthly)

print("\n=== 집계 2: 지역별 매출 합계 (화면의 막대 그래프) ===")
by_region = df.groupby("region")["sales"].sum()
print(by_region)
print("\n총 매출:", df["sales"].sum(), "원 / 주문 건수:", len(df), "건")
