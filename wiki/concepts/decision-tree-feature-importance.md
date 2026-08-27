---
title: Decision Tree와 특성 중요도
created: 2026-07-31
updated: 2026-07-31
type: concept
tags: [python, curriculum]
sources:
  - raw/KoreaICT/11. Machine Learning/2026.07.09(목)/2026.07.09(목).md
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/2026.07.22(수).md
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125455.png
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125507.png
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125518.png
  - raw/KoreaICT/11. Machine Learning/Machine Learning 총정리/Machine Learning 총정리.md
  - raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/e.clsss.decision_tree/hotel_booking_satisfaction_score.py
  - raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/dataIn/Europe Hotel Booking Satisfaction Score.csv
status: growing
confidence: high
---

# Decision Tree와 특성 중요도

## 정의

Decision Tree는 feature에 대한 질문을 순서대로 던져 데이터를 나누고, 마지막 leaf node에서 class나 값을 예측하는 model이다. 분류 tree는 각 분기로 class 불순도(impurity)를 줄이는 방향을 찾는다.

2026-07-09에는 유방암 분류 예제로 tree·entropy·information gain을 처음 다뤘고, 07-22에는 호텔 만족도 데이터로 탐색→학습→tree 시각화→특성 중요도→confusion matrix→새 입력 예측까지 전체 사용 흐름을 완성했다.

## 왜 중요한가

Tree는 “어떤 질문을 어떤 순서로 사용했는가”를 시각화하거나 text rule로 확인할 수 있어 예측 과정을 설명하기 쉽다. 하지만 tree가 깊어질수록 train sample의 세부 noise까지 외워 과적합하기 쉽고, 해석 가능하다는 이유만으로 인과관계나 공정성이 보장되지는 않는다.

## 핵심 구조

| 요소 | 의미 | 호텔 수업 예시 |
|---|---|---|
| root node | 첫 질문 | `Hotel wifi service <= 3.5` |
| internal node | 중간 분기 질문 | entertainment·location·booking 평가 |
| branch | 질문 결과에 따른 경로 | 조건이 True/False인 경로 |
| leaf node | 최종 class·값 | 만족/불만족 예측 |
| impurity | node 안 class가 섞인 정도 | 첨부 tree의 Gini 값 |
| information gain | 분할 후 impurity 감소량 | feature·threshold 선택 기준 |

## 학습과 예측 흐름

```python
from sklearn.tree import DecisionTreeClassifier

model = DecisionTreeClassifier()
model.fit(x_train, y_train)
prediction = model.predict(x_test)
importance = model.feature_importances_
```

1. 현재 node에서 후보 feature와 threshold를 비교한다.
2. 분할 뒤 impurity가 많이 줄어드는 질문을 선택한다.
3. 각 자식 node에서 같은 과정을 반복한다.
4. stop 조건에 도달하면 leaf가 된다.
5. 새 sample은 root부터 조건을 따라 leaf까지 이동한다.

## Gini·entropy·information gain

- **Gini impurity:** 한 node에서 임의로 class를 붙였을 때 섞임이 얼마나 큰지 나타내는 기준이다.
- **Entropy:** class 분포의 불확실성을 나타내는 기준이다.
- **Information gain:** 부모보다 자식 node들의 impurity가 얼마나 줄었는지 나타낸다.

두 기준은 계산식이 다르지만, 모두 class가 더 잘 분리되는 질문을 찾는 데 사용한다. 수치가 낮은 node가 항상 전체 model에서 더 중요한 feature라는 뜻은 아니다.

## 2026-07-22 호텔 만족도 사례

실제 CSV는 103,904행×17열이며 날짜 code는 서비스 평가 10개를 feature, `satisfaction`을 label로 사용한다. 70/30 stratified split로 train 72,732개, test 31,172개가 된다.

첨부 tree에서 확인되는 분기는 다음과 같다.

- root: `Hotel wifi service <= 3.5`, samples 72,732, value `[41215, 31517]`
- 왼쪽: `Common Room entertainment <= 3.5`
- 오른쪽: `Hotel wifi service <= 4.5`
- 다음 단계: `Departure/Arrival convenience`, `Hotel location`, `Ease of Online booking`

첨부는 깊이 2까지만 보이고 하위 node는 생략 표시된다. 이것은 독립 교육 source의 `plot_tree(..., max_depth=2)`와 대응한다.

## model 깊이와 표시 깊이는 다르다

```python
# model 자체의 복잡도를 제한
model = DecisionTreeClassifier(max_depth=3, random_state=42)

# 이미 학습된 model을 화면에서 깊이 2까지만 표시
plot_tree(model, max_depth=2)
```

`plot_tree`의 `max_depth`는 그림에 보이는 범위만 제한한다. 날짜·교육 source는 classifier에 `max_depth`를 주지 않아 실제 model은 더 깊게 학습될 수 있다. tree 과적합을 제어하려면 `DecisionTreeClassifier`의 `max_depth`, `min_samples_split`, `min_samples_leaf` 같은 hyperparameter를 설정해야 한다.

## 특성 중요도

`feature_importances_`는 tree 전체에서 각 feature가 impurity 감소에 기여한 정도를 정규화한 값이다. 07-22 첨부 graph에서는 다음 순서가 두드러진다.

1. Hotel wifi service: 약 0.38
2. Departure/Arrival convenience: 약 0.15
3. Common Room entertainment: 약 0.13
4. Hotel location: 약 0.11
5. Other service: 약 0.06

### 해석할 때 지켜야 할 경계

- 중요도가 높다는 것은 **이 데이터와 이 tree의 분기 기여도**가 높다는 뜻이다.
- 원인과 결과를 증명하지 않는다.
- 서로 비슷한 feature가 있으면 중요도가 나뉘거나 하나에 몰릴 수 있다.
- random seed와 train split이 바뀌면 tree 구조·순위가 달라질 수 있다.
- 범주 수나 가능한 분할이 많은 feature에 편향될 수 있다.

## 평가와 confusion matrix

07-22 첨부 matrix는 행 Actual, 열 Predicted이며 0행은 16,353·1,311, 1행은 1,487·12,021이다. 전체 31,172개 중 대각선 정답은 28,374개라 accuracy는 약 91.02%다.

그러나 accuracy만으로 어느 오류가 더 중요한지 알 수 없다. 만족 고객을 불만족으로 예측한 경우와 불만족 고객을 만족으로 예측한 경우의 업무 비용이 다를 수 있으므로 [[concepts/classification-evaluation-metrics|분류 성능 평가]]의 precision·recall과 class 의미를 함께 확인해야 한다.

## scaling과 leakage

Tree는 거리나 dot product보다 값의 순서와 threshold를 사용하므로 일반적으로 StandardScaler나 Min-Max scaling이 필수는 아니다. 그렇더라도 다음 원칙은 그대로 적용된다.

- train/test는 model 학습 전에 분리한다.
- 결측 대체나 category encoding에서 통계를 학습한다면 train에만 fit한다.
- test 성능으로 model을 반복 선택하고 같은 test를 최종 평가로 재사용하지 않는다.
- label이나 미래 정보가 feature에 섞이지 않았는지 확인한다.

## artifact와 재현성

07-22에는 tree·특성 중요도·confusion matrix 이미지가 실제 남아 있다. 이는 특정 실행의 결과 graph가 존재한다는 근거다. 다만 날짜 MD와 독립 교육 source는 표시 깊이와 heatmap 범위가 다른 판본이고, classifier에 `random_state`가 없어 같은 graph의 완전 재현을 보장하지 않는다.

`plot_tree`, `savefig`, `export_text` 호출은 각각 시각화·저장·rule 생성 의도다. 물리 파일이나 stdout을 확인하지 않고 모든 artifact가 저장됐다고 단정하지 않는다.

## 자주 헷갈리는 점

- **Tree 중요도 vs 상관계수:** 중요도는 model 분기 기여, 상관계수는 두 변수의 선형 동행 정도다.
- **설명 가능성 vs 인과성:** 분기 경로를 읽을 수 있어도 원인 관계가 증명되지는 않는다.
- **표시 깊이 vs model 깊이:** `plot_tree(max_depth=...)`와 classifier의 `max_depth`는 책임이 다르다.
- **class index:** confusion matrix의 0·1 위치를 실제 label 이름과 연결하려면 class 순서를 확인해야 한다.
- **train accuracy:** 깊은 tree의 높은 train score는 일반화보다 과적합 신호일 수 있다.

## 관련 개념

- [[summaries/2026-07-09-machine-learning-classification-evaluation|2026-07-09 Machine Learning 분류와 성능 평가]]
- [[summaries/2026-07-22-machine-learning-fashion-mnist-hotel-decision-tree|2026-07-22 Fashion MNIST와 호텔 만족도 Decision Tree]]
- [[concepts/classification-evaluation-metrics|분류 성능 평가]]
- [[concepts/machine-learning-model-lifecycle|Machine Learning 모델 생명주기]]
- [[concepts/k-fold-cross-validation-generalization|K-fold 교차 검증과 일반화]]
- [[entities/scikit-learn|scikit-learn]]
- [[entities/seaborn|Seaborn]]

## 출처

- `raw/KoreaICT/11. Machine Learning/2026.07.09(목)/2026.07.09(목).md`
- `raw/KoreaICT/11. Machine Learning/2026.07.22(수)/2026.07.22(수).md`
- `raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125455.png`
- `raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125507.png`
- `raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125518.png`
- `raw/KoreaICT/11. Machine Learning/Machine Learning 총정리/Machine Learning 총정리.md`
- `raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/e.clsss.decision_tree/hotel_booking_satisfaction_score.py`
- `raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/dataIn/Europe Hotel Booking Satisfaction Score.csv`
