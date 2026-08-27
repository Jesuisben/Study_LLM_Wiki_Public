---
title: 2026-07-22 Fashion MNIST와 호텔 만족도 Decision Tree
created: 2026-07-31
updated: 2026-07-31
type: summary
tags: [python, curriculum, study-log]
sources:
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/2026.07.22(수).md
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722093808.png
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722093822.png
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722094005.png
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125417.png
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125438.png
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125455.png
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125507.png
  - raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/Pasted image 20260722125518.png
  - raw/KoreaICT/11. Machine Learning/Machine Learning 총정리/Machine Learning 총정리.md
  - raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/h.softmax/fashionMnistExam.py
  - raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/Utility/keras_graph_util.py
  - raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/e.clsss.decision_tree/hotel_booking_satisfaction_score.py
  - raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/dataIn/Europe Hotel Booking Satisfaction Score.csv
  - raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/dataIn/hotel_satisfaction_new.csv
status: growing
confidence: high
---

# 2026-07-22 Fashion MNIST와 호텔 만족도 Decision Tree

## 한 줄 요약

Fashion MNIST 의류 이미지를 Dense softmax 신경망으로 분류하고, Seaborn으로 호텔 설문 데이터를 탐색한 뒤 Decision Tree의 분기·특성 중요도·confusion matrix·새 데이터 예측까지 연결해 **이미지 다중 분류와 표 데이터 분류의 전체 흐름**을 비교한 날이다.

## 전체 교시와 학습 흐름

| 교시 | 학습 내용 | 흐름에서의 역할 |
|---|---|---|
| 1~4교시 | Fashion MNIST 확인·정규화·16개 이미지 시각화·Dense softmax model 학습·평가·예측 | 07-10 MNIST 신경망을 숫자에서 의류 10종 분류로 확장 |
| 4교시 | Seaborn 소개 | 표 데이터의 범주 빈도와 상관관계를 model 전에 탐색하는 도구 학습 |
| 4~7교시 | 호텔 만족도 CSV 탐색→Decision Tree→tree/중요도/matrix→새 입력 예측·규칙 출력 | 07-09의 Decision Tree를 실제 서비스 설문 분류 pipeline으로 재방문 |
| 8교시 | 회의 | 별도 학습 내용은 기록되지 않음 |

## 왜 이 순서로 배웠는가

07-10에는 MNIST 숫자 image로 Dense network의 layer·activation·loss·optimizer를 배웠다. 07-22에는 같은 28×28 grayscale 구조를 Fashion MNIST 의류 10종에 적용해, 입력 domain이 바뀌어도 `정규화 → model 구성 → fit → evaluate → predict`가 반복된다는 점을 확인했다.

오후에는 image tensor가 아니라 호텔 설문 표를 사용했다. 먼저 [[entities/seaborn|Seaborn]]으로 분포와 변수 관계를 보고, [[concepts/decision-tree-feature-importance|Decision Tree]]로 만족도를 분류했다. 이 흐름은 model을 먼저 돌리는 것이 아니라 **데이터 구조 확인 → 탐색적 분석 → feature/label 정의 → 분리 → 학습 → 오류·규칙 해석** 순서가 중요하다는 [[concepts/machine-learning-model-lifecycle|Machine Learning 모델 생명주기]]의 마무리 사례다.

## Fashion MNIST 실습

### 입력과 model

- 28×28 grayscale 의류 image, class 10개
- class: T-shirt/top, Trouser, Pullover, Dress, Coat, Sandal, Shirt, Sneaker, Bag, Ankle boot
- pixel을 255로 나눠 0~1로 정규화
- `Flatten`으로 28×28을 784개 값으로 변환
- Dense 128 ReLU 두 층 뒤 Dense 10 softmax 출력
- 정수 label을 유지하고 `sparse_categorical_crossentropy` 사용
- Adam optimizer, 5 epochs

```python
model = Sequential([
    Flatten(input_shape=(28, 28)),
    Dense(128, activation="relu"),
    Dense(128, activation="relu"),
    Dense(10, activation="softmax"),
])
model.compile(
    loss="sparse_categorical_crossentropy",
    optimizer="adam",
    metrics=["accuracy"],
)
```

one-hot label과 `categorical_crossentropy`만이 다중 분류의 유일한 조합은 아니다. 이 실습처럼 정수 label을 그대로 두면 sparse categorical loss를 사용할 수 있다.

### 첨부 그림 01~03 실제 확인

1. **그림01:** train 0번째 image는 ankle boot 형태이며, x/y축은 0~약 27 pixel index, colorbar는 0~250대 pixel intensity를 표시한다. 정규화 전 원본 pixel 범위를 보여 준다.
2. **그림02:** 4×4로 16개 grayscale image를 배치했다. 표시 label은 Ankle boot, T-shirt/top, Dress, Pullover, Sneaker, Sandal 등이며 날짜 code의 `plot_gray_image(..., 4, 4, ...)`와 대응한다.
3. **그림03:** image와 class별 probability bar가 한 쌍으로 16개 배치됐다. caption은 `예측 class 확률 (실제 class)` 형식이다. 맞은 예측은 파란 caption, 틀린 예측은 빨간 caption이다. 왼쪽 아래 표본은 실제 Sneaker인데 `Sandal 92% (Sneaker)`로 잘못 예측됐다.

그림 3개는 해당 시각화 artifact가 실제 존재함을 증명한다. 그러나 노트에 test loss·전체 test accuracy stdout과 `dataframe.csv`가 남아 있지 않으므로, 정확한 전체 성능이나 CSV 저장 성공까지 증명하지는 않는다.

## Seaborn과 호텔 데이터 탐색

### 입력 구조

실제 CSV를 점검하면 103,904행×17열이고 빈 cell은 0개다. label은 다음과 같다.

- `neutral or dissatisfied`: 58,879개
- `satisfied`: 45,025개

날짜 code는 7번째~16번째 열의 서비스 평가 10개를 feature로, 마지막 `satisfaction`을 label로 사용한다. `stratify=y`, `random_state=42`, test 30%로 나눠 train 72,732개와 test 31,172개가 된다.

### countplot과 correlation heatmap

- Wi-Fi countplot은 `Hotel wifi service` 0~5 빈도를 표시한다. 2와 3이 각각 약 26,000개로 가장 많고 0은 약 3,000개로 가장 적다.
- heatmap에는 `Age`와 서비스 평가 10개가 보인다.
- 눈에 띄는 양의 상관은 `Hotel wifi service`–`Ease of Online booking` 약 0.72, `Common Room entertainment`–`Cleanliness` 약 0.69, `Stay comfort`–`Cleanliness` 약 0.68이다.
- 상관계수는 함께 움직이는 정도이지 인과관계나 model 성능이 아니다.

heatmap에 `Age`가 포함된 것은 `df.iloc[:, 1:]`을 사용한 독립 교육 source 판본과 대응한다. 날짜 MD의 `df.iloc[:, 6:]` code라면 `Age`가 제외되므로, 첨부를 날짜 MD에 적힌 정확히 같은 code 판본의 결과라고 단정하면 안 된다.

## 호텔 만족도 Decision Tree

### 처리 흐름

1. CSV·column·결측 확인
2. Wi-Fi 빈도와 수치형 상관 heatmap 탐색
3. 서비스 평가 10개 feature와 만족도 label 분리
4. label 비율을 유지한 70/30 split
5. `DecisionTreeClassifier` fit
6. tree 일부와 `feature_importances_` 시각화
7. train/test accuracy와 confusion matrix 계산
8. 새 2행×10 feature CSV 예측
9. `export_text`로 tree rule 출력

### 첨부 tree와 특성 중요도

- tree root는 `Hotel wifi service <= 3.5`, `samples = 72732`, `value = [41215, 31517]`이다.
- 다음 주요 분기는 `Common Room entertainment <= 3.5`와 `Hotel wifi service <= 4.5`다.
- 그 아래에는 `Departure/Arrival convenience`, `Hotel location`, `Ease of Online booking`이 사용된다.
- 첨부는 root 아래 두 단계와 생략된 하위 node를 보여 주므로 교육 source의 `max_depth=2` 시각화와 대응한다. 날짜 MD code에는 `TREE_MAX_DEPTH=3`이 있어 판본이 다르다.
- 특성 중요도는 Wi-Fi 약 0.38이 가장 크고, Departure/Arrival convenience 약 0.15, Common Room entertainment 약 0.13, Hotel location 약 0.11 순이다.

중요도가 크다는 것은 **그 tree의 impurity 감소에 많이 기여했다**는 뜻이다. 해당 feature가 만족도의 원인이라고 증명하거나 다른 표본·seed에서도 같은 순위를 보장하지 않는다. model에 `random_state`가 없어 정확한 tree와 중요도는 재실행마다 달라질 수 있다.

### Confusion Matrix 실제 수치

첨부 matrix는 행이 Actual, 열이 Predicted다.

| Actual \ Predicted | 0 | 1 |
|---|---:|---:|
| 0 | 16,353 | 1,311 |
| 1 | 1,487 | 12,021 |

- 전체 test sample: 31,172개
- 대각선 정답: 28,374개
- matrix로 계산한 accuracy: 약 91.02%
- CSV label의 정렬 순서는 `neutral or dissatisfied`, `satisfied`지만, 그림 축에는 class명이 아니라 0·1 위치만 보인다. 해석할 때 axis 방향과 class 순서를 함께 확인해야 한다.

이 matrix는 실제 평가 graph artifact다. 하지만 한 번의 holdout 결과이며, model의 일반화·공정성·운영 적합성을 단독으로 증명하지 않는다.

## 코드 판본과 artifact 경계

| 항목 | 확인된 것 | 확대하면 안 되는 것 |
|---|---|---|
| Fashion MNIST | image 3개, model·evaluate·predict·CSV 저장 code | 정확한 전체 test metric, CSV 물리 존재, 현재 환경 재실행 성공 |
| 호텔 입력 | 실제 103,904×17 CSV, 결측 0, label 개수 | 데이터 대표성·label 품질이 완벽하다는 결론 |
| 호텔 graph | countplot·heatmap·tree·중요도·matrix 5개 | 모두 날짜 MD의 동일 code 판본에서 생성됐다는 결론 |
| Decision Tree | split·fit·score·predict·rule export code | 고정 seed 없는 tree의 완전 재현 |
| 저장 | `savefig`·file write 호출 | 모든 출력 파일이 교육자료 `dataOut`에 현재 남아 있다는 결론 |

특히 첨부 heatmap의 `Age`와 tree 표시 깊이 2는 날짜 MD보다 독립 교육 source와 더 잘 맞는다. 같은 학습 주제의 서로 다른 판본을 하나의 실행으로 합치지 않는다.

## 헷갈리기 쉬운 점

- softmax는 class별 score를 합 1의 분포로 바꾸지만 가장 큰 값이 정답임을 보장하지 않는다.
- Fashion MNIST의 pixel 0~1 변환은 입력 scale 정규화이고, label encoding과 다른 처리다.
- Seaborn heatmap의 상관계수와 Decision Tree의 feature importance는 서로 다른 값이다.
- Tree는 일반적으로 feature scaling이 필수는 아니지만 train/test 분리와 leakage 방지는 여전히 필요하다.
- accuracy 91.02%만으로 어느 class의 오류가 중요한지 알 수 없다. confusion matrix의 두 비대각선 오류와 업무 비용을 함께 봐야 한다.
- `plot_tree(max_depth=2)`는 model 자체를 깊이 2로 제한하는 것이 아니라 이미 학습한 tree의 표시 깊이를 제한한다. model 복잡도를 제한하려면 classifier 생성 시 `max_depth`를 지정해야 한다.

## 이전·다음 연결

- 이전 image 신경망: [[summaries/2026-07-10-machine-learning-text-classification-neural-network|2026-07-10 텍스트 분류와 신경망 입문]], [[concepts/neural-network-training-basics|신경망 학습 기초]]
- 이전 Decision Tree·평가: [[summaries/2026-07-09-machine-learning-classification-evaluation|2026-07-09 분류와 성능 평가]], [[concepts/classification-evaluation-metrics|분류 성능 평가]]
- 직전 일반화 평가: [[summaries/2026-07-21-machine-learning-knn-cross-validation|2026-07-21 KNN과 K-fold 신경망 평가]]
- 도구: [[entities/keras|Keras]], [[entities/scikit-learn|scikit-learn]], [[entities/pandas|Pandas]], [[entities/matplotlib|matplotlib]], [[entities/seaborn|Seaborn]]

## 출처

- `raw/KoreaICT/11. Machine Learning/2026.07.22(수)/2026.07.22(수).md`
- `raw/KoreaICT/11. Machine Learning/2026.07.22(수)/첨부파일/`의 이미지 8개
- `raw/KoreaICT/11. Machine Learning/Machine Learning 총정리/Machine Learning 총정리.md`
- `raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/h.softmax/fashionMnistExam.py`
- `raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/Utility/keras_graph_util.py`
- `raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/e.clsss.decision_tree/hotel_booking_satisfaction_score.py`
- `raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/dataIn/Europe Hotel Booking Satisfaction Score.csv`
- `raw/KoreaICT/11. Machine Learning/교육 자료/머신러닝/dataIn/hotel_satisfaction_new.csv`
