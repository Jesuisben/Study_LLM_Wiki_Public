---
title: Seaborn
created: 2026-07-31
updated: 2026-07-31
type: entity
tags: [python]
sources:
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/2026.07.22(수).md
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125417.png
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125438.png
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125507.png
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125518.png
  - raw/KoreaICT/11. Machine Learning/Machine Learning 총정리/Machine Learning 총정리.md
  - raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/e.clsss.decision_tree/hotel_booking_satisfaction_score.py
status: growing
confidence: high
---

# Seaborn

## 무엇인가

Seaborn은 [[entities/matplotlib|matplotlib]]를 기반으로 통계 그래프를 비교적 간단한 API와 일관된 style로 그리는 Python 시각화 library다. Pandas DataFrame의 column 이름을 직접 지정해 범주 빈도, 변수 관계, matrix를 표현하기 좋다.

## 이 위키에서의 맥락

2026-07-22 호텔 만족도 Decision Tree 실습에서 독립적인 도구로 처음 소개됐다. model 학습 전에 Wi-Fi 평가 분포와 feature 상관관계를 탐색하고, 학습 뒤에는 feature importance와 confusion matrix를 시각화했다. 즉, Seaborn은 model 자체가 아니라 **입력 데이터 탐색과 평가 결과 표현**을 담당했다.

## 핵심 기능과 수업 사례

| API | 역할 | 07-22 사례 |
|---|---|---|
| `countplot` | 범주별 관측 개수 | `Hotel wifi service` 0~5 빈도 |
| `heatmap` | 2차원 matrix를 색과 annotation으로 표현 | 상관계수·confusion matrix |
| `barplot` | 범주별 수치 비교 | Decision Tree feature importance |
| `pairplot` | 여러 수치 변수의 분포·쌍별 관계 | 총정리에서 탐색 도구로 연결 |

```python
import seaborn as sns

sns.countplot(data=df, x="Hotel wifi service")
sns.heatmap(df_corr, annot=True, cmap="Blues")
sns.barplot(x=importance, y=feature_names)
```

## 2026-07-22 실제 첨부 결과

### Wi-Fi countplot

x축은 `Hotel wifi service` 0~5, y축은 count다. 2와 3이 각각 약 26,000개로 가장 많고, 0은 약 3,000개로 가장 적다. 이 graph는 범주 분포를 보여 주지만 만족도와의 인과관계나 예측력을 직접 말하지 않는다.

### correlation heatmap

첨부 heatmap에는 `Age`와 서비스 평가 10개가 있으며 각 cell에 상관계수가 표시된다. 눈에 띄는 양의 상관은 Wi-Fi–온라인 예약 편의 약 0.72, 공용실 엔터테인먼트–청결 약 0.69, 숙박 편안함–청결 약 0.68이다.

상관계수 heatmap은 선형 관계 탐색 도구다. 높은 상관은 원인 관계가 아니며, 비선형 관계·범주 의미·다중공선성·표본 편향을 자동으로 해결하지 않는다.

### feature importance barplot

Decision Tree의 `feature_importances_`를 내림차순으로 정리해 Wi-Fi가 약 0.38로 가장 크게 보인다. 이 값은 Seaborn이 계산한 것이 아니라 scikit-learn model이 만든 수치를 Seaborn이 그린 것이다.

### confusion matrix heatmap

Actual×Predicted 2×2 matrix의 네 값을 색과 숫자로 표현한다. Seaborn은 matrix를 읽기 쉽게 그리지만 TP·FP·FN·TN 의미와 accuracy·precision·recall 계산 책임은 [[concepts/classification-evaluation-metrics|분류 성능 평가]]에 있다.

## matplotlib·Pandas·scikit-learn과의 책임 구분

- [[entities/pandas|Pandas]]: CSV를 DataFrame으로 읽고 column·상관계수·중요도 표를 준비한다.
- [[entities/scikit-learn|scikit-learn]]: split, Decision Tree 학습, prediction, importance와 confusion matrix를 계산한다.
- **Seaborn:** 준비된 DataFrame·matrix를 통계 graph로 표현한다.
- [[entities/matplotlib|matplotlib]]: figure 크기, title·axis, font, 저장과 low-level canvas를 담당한다.

Seaborn 호출 뒤 `plt.savefig()`를 사용하는 것은 두 library가 경쟁 관계가 아니라 함께 동작함을 보여 준다.

## 판본과 artifact 경계

첨부 heatmap에는 `Age`가 포함되어 독립 교육 source의 `df.iloc[:, 1:]` 범위와 대응한다. 날짜 MD code의 `df.iloc[:, 6:]` 범위와는 다르므로 같은 학습 주제의 다른 판본이다.

첨부 4개는 countplot·correlation heatmap·feature importance·confusion matrix가 실제 생성된 artifact라는 근거다. 그러나 `sns.*`·`savefig` 호출만으로 전체 program 실행, 모든 출력 파일의 현재 존재, model 재현을 자동 증명하지 않는다.

## 자주 헷갈리는 점

- Seaborn은 Machine Learning model이 아니라 시각화 library다.
- heatmap은 상관계수도, confusion matrix도 그릴 수 있으므로 입력 matrix의 의미를 먼저 확인해야 한다.
- `annot=True`는 cell 값을 표시할 뿐 그 값의 품질을 검증하지 않는다.
- feature importance graph의 값은 Decision Tree가 계산한다.
- 한글 제목·축이 깨지면 Seaborn보다 matplotlib font 설정 문제일 수 있다.
- graph가 보기 좋다고 데이터의 결측·자료형·label 오류가 해결된 것은 아니다.

## 학습 이력과 관련 페이지

- 첫 수업: [[summaries/2026-07-22-machine-learning-fashion-mnist-hotel-decision-tree|2026-07-22 Fashion MNIST와 호텔 만족도 Decision Tree]]
- model 해석: [[concepts/decision-tree-feature-importance|Decision Tree와 특성 중요도]]
- 평가: [[concepts/classification-evaluation-metrics|분류 성능 평가]]
- 데이터 준비: [[entities/pandas|Pandas]]
- 기반 시각화: [[entities/matplotlib|matplotlib]]
- model toolkit: [[entities/scikit-learn|scikit-learn]]

## 프로젝트·면접에서 설명할 관점

“Seaborn은 Pandas가 준비한 표와 scikit-learn이 계산한 metric을 matplotlib 위에서 통계 그래프로 표현한다. 수업에서는 countplot·correlation heatmap으로 model 전 데이터를 탐색하고, importance·confusion matrix로 model 후 결과를 해석했다”고 설명할 수 있다.

## 출처

- `raw/KoreaICT/11. Machine Learning/2026.07.22(수)/2026.07.22(수).md`
- `raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125417.png`
- `raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125438.png`
- `raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125507.png`
- `raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125518.png`
- `raw/KoreaICT/11. Machine Learning/Machine Learning 총정리/Machine Learning 총정리.md`
- `raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/e.clsss.decision_tree/hotel_booking_satisfaction_score.py`
