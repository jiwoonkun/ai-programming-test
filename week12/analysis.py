"""12주차 실습: 성적 CSV 정제와 반별 통계 분석."""
from pathlib import Path

import pandas as pd

폴더 = Path(__file__).parent


def 정제(df):
    """빈 점수, 중복, 범위 밖 점수를 지우고 남은 행 수를 단계마다 출력한다."""
    df = df.copy()  # 원본은 고치지 않는다
    print("시작", len(df))

    df = df.dropna(subset=["점수"])  # 점수가 빈 행 삭제
    print("빈칸 제거", len(df))

    df = df.drop_duplicates()  # 모든 열이 같은 행은 하나만 남김
    print("중복 제거", len(df))

    df["반"] = df["반"].str.strip()  # 앞뒤 공백 제거
    df["과목"] = df["과목"].str.strip()

    df = df[df["점수"].between(0, 100)]  # 0~100 밖 삭제
    print("범위 밖 제거", len(df))
    return df


def 통계표(df):
    """반별 개수, 평균, 중앙값, 최댓값 (소수 둘째 자리)."""
    return df.groupby("반")["점수"].agg(["count", "mean", "median", "max"]).round(2)


def 반별평균(df):
    """반 이름을 키로 하는 평균 Series."""
    return 통계표(df)["mean"]


if __name__ == "__main__":
    본 = 정제(pd.read_csv(폴더 / "scores_2026.csv"))

    print("\n[필터링] 수학만")
    수학 = 본[본["과목"] == "수학"]
    print(len(수학), "행")
    print("1반이면서 90점 이상:", len(본[(본["반"] == "1반") & (본["점수"] >= 90)]), "행")

    print("\n[그룹화] 반별 평균")
    print(본.groupby("반")["점수"].mean().round(2))
    print("\n[그룹화] 과목 × 반 평균")
    print(본.groupby(["과목", "반"])["점수"].agg(["mean", "count"]).round(2))

    print("\n[통계]")
    print(통계표(본))

    print("\n[검증] 합계 일치:", 본.groupby("반")["점수"].sum().sum(), 본["점수"].sum())
    print("[검증] 개수 일치:", 본.groupby("반")["점수"].count().sum(), len(본))
    표본 = 본[(본["반"] == "1반") & (본["과목"] == "수학")]["점수"]
    print("[검증] 스팟체크 1반 수학 원본 값:", 표본.tolist())
