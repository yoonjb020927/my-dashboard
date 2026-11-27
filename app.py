import streamlit as st  # 화면을 만드는 라이브러리
import pandas as pd  # 표 데이터를 다루는 라이브러리 (Python 안의 엑셀)

DATA_FILE = "sales_sample.csv"  # 데이터 파일 이름 (app.py와 같은 폴더, 상대경로)
REQUIRED_COLUMNS = ["date", "region", "category", "sales", "quantity"]  # 꼭 있어야 하는 열
ALL_CATEGORIES = "전체"  # 카테고리 드롭다운에서 '모두 보기'를 뜻하는 값

st.set_page_config(page_title="매출 대시보드", layout="wide")  # 브라우저 탭 제목, 넓은 화면
st.title("지역별 매출 대시보드")  # 맨 위 제목
st.caption("영업 팀장이 지역·카테고리별 매출을 보고 다음 달 판촉을 집중할 지역을 정하는 화면")  # 화면 기획 한 줄
st.caption("데이터 출처: 수업용 sales_sample.csv · 기간 2026-01-01 ~ 2026-10-30 · 단위: 원")


# ---------- 1. 데이터 불러오기 ----------
@st.cache_data  # 한 번 읽은 CSV를 기억해 두고, 조건을 바꿀 때 다시 읽지 않는다
def load_data(path: str) -> pd.DataFrame:
    return pd.read_csv(path, encoding="utf-8-sig")  # CSV를 표(DataFrame)로 읽기, 한글 깨짐 방지


try:
    df = load_data(DATA_FILE)
except FileNotFoundError:  # 파일이 없을 때 빨간 에러 대신 안내
    st.error(f"'{DATA_FILE}' 파일을 찾을 수 없습니다. app.py와 같은 폴더에 파일이 있는지 확인해 주세요.")
    st.stop()

missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]  # 없는 열 찾기
if missing:
    st.error(f"CSV에 다음 열이 없습니다: {', '.join(missing)}. 열 이름을 확인해 주세요.")
    st.stop()

df = df.assign(date=pd.to_datetime(df["date"]))  # 글자로 된 날짜를 진짜 날짜로 바꾼 새 표


# ---------- 2. 사이드바 조건(필터) ----------
st.sidebar.header("조건 선택")

region_options = sorted(df["region"].unique())  # 지역 목록
regions = st.sidebar.multiselect("지역 (여러 개 선택)", region_options, default=region_options)

category_options = [ALL_CATEGORIES] + sorted(df["category"].unique())  # '전체' + 카테고리 목록
category = st.sidebar.selectbox("카테고리", category_options)

min_day = df["date"].min().date()  # 데이터의 첫 날짜
max_day = df["date"].max().date()  # 데이터의 마지막 날짜
start_day, end_day = st.sidebar.slider(
    "기간", min_value=min_day, max_value=max_day, value=(min_day, max_day), format="YYYY-MM-DD"
)

# 세 조건을 모두 만족하는 행만 남긴 표 = filtered
condition = (
    df["region"].isin(regions)  # 고른 지역 중 하나인가
    & df["date"].dt.date.between(start_day, end_day)  # 기간 안인가
)
if category != ALL_CATEGORIES:  # '전체'가 아니면 카테고리도 거른다
    condition = condition & (df["category"] == category)
filtered = df[condition]

st.sidebar.write(f"선택 조건: **{len(filtered)}건** / 전체 {len(df)}건")


# ---------- 3. 0건 처리 ----------
# 필터 바로 아래, 지표·그래프보다 먼저 검사한다
if filtered.empty:
    st.info("조건에 맞는 데이터가 0건입니다. 지역을 하나 이상 고르거나 기간·카테고리를 넓혀 보세요.")
    st.stop()  # 여기서 화면 그리기를 멈춘다 → 아래 지표·그래프·표는 그리지 않음


# ---------- 4. 지표 카드 ----------
total_sales = int(filtered["sales"].sum())  # 총 매출
order_count = len(filtered)  # 주문 건수 = 행 개수
avg_order = total_sales / order_count  # 평균 주문액 (0건은 위에서 막았으므로 0으로 나누지 않음)

col1, col2, col3 = st.columns(3)
col1.metric("총 매출", f"{total_sales / 10000:,.0f}만원")  # 숫자가 길어 잘리지 않게 만원 단위로 표시
col2.metric("주문 건수", f"{order_count:,}건")
col3.metric("평균 주문액", f"{avg_order:,.0f}원")


# ---------- 5. 그래프 ----------
monthly = filtered.groupby(filtered["date"].dt.strftime("%Y-%m"))["sales"].sum()  # 월별 매출 합계
by_region = filtered.groupby("region")["sales"].sum().sort_values(ascending=False)  # 지역별 매출 합계

left, right = st.columns(2)
with left:
    st.subheader("월별 매출 추이")
    st.line_chart(monthly)  # 시간에 따른 변화 → 선 그래프
with right:
    st.subheader("지역별 매출 비교")
    st.bar_chart(by_region)  # 항목끼리 크기 비교 → 막대 그래프


# ---------- 6. 상세 표 ----------
st.subheader("상세 데이터")
table = filtered.sort_values("date").assign(date=lambda t: t["date"].dt.strftime("%Y-%m-%d"))  # 날짜를 보기 좋게
st.dataframe(table, hide_index=True, width="stretch")  # 표를 화면 폭에 맞춤


# ---------- 7. 경영 판단 ----------
top_region = by_region.index[0]  # 매출 1위 지역
top_share = by_region.iloc[0] / total_sales * 100  # 1위 지역의 매출 비중(%)
st.subheader("이 화면으로 내릴 수 있는 경영 판단")
st.write(
    f"선택한 조건에서 매출 1위 지역은 **{top_region}**(전체의 {top_share:.0f}%)입니다. "
    "매출이 낮은 지역은 카테고리를 바꿔 가며 원인을 찾고, 다음 달 판촉 예산을 어디에 둘지 정하는 데 씁니다."
)
