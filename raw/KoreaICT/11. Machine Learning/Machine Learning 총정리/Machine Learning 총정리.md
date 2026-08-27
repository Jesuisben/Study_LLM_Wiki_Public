Machine Learning 총정리 (2026.07.08(수) ~ 2026.07.22(수))

#### \# Machine Learning 수업의 전체 흐름
Machine Learning 수업은 Python과 Pandas로 데이터를 다루는 능력을 바탕으로, 데이터에서 규칙을 학습하고 새로운 값을 예측하는 전체 과정을 익히는 과정이었다.

처음에는 AI·Machine Learning·Deep Learning의 관계와 지도 학습·비지도 학습·강화 학습을 구분했다. 이어 자동차 연비 데이터를 이용한 선형회귀로 feature와 label을 나누고, train/test split 뒤 model을 학습·예측·평가하는 기본 흐름을 배웠다.

그 다음에는 SVM·KNN·Decision Tree로 분류 문제를 다루고, confusion matrix·accuracy·precision·recall·F1·ROC/AUC로 결과를 평가했다. 문자열은 그대로 계산할 수 없으므로 CountVectorizer·BoW·TF-IDF·Word2Vec으로 text를 숫자로 표현하고, Naive Bayes·MLPClassifier·직접 구현한 Bayesian filter로 분류하는 방법도 배웠다.

신경망 구간에서는 Keras의 Sequential model, Dense layer, activation, loss, optimizer, epoch를 익혔다. MNIST·Fashion MNIST image를 Dense network로 분류하고, CNN의 convolution·pooling·padding·Dropout으로 이미지의 공간적 특징을 다루는 방법까지 확장했다.

비지도 학습에서는 Euclidean distance·cosine similarity, hierarchical clustering, dendrogram, MDS, KMeans를 배웠다. 후반에는 VGG16 사전 학습 model을 이용한 image prediction, K-fold cross validation을 이용한 일반화 평가, Seaborn을 활용한 탐색적 데이터 분석과 호텔 만족도 Decision Tree 분류를 다뤘다.


#### \# 날짜별 학습 흐름
- 2026.07.08: AI·ML·DL, 학습 유형, 회귀·분류·군집, `auto-mpg` 단순·다중 선형회귀
- 2026.07.09: confusion matrix와 분류 지표, SVM, ROC/AUC, KNN, Decision Tree, ensemble
- 2026.07.10: CountVectorizer, Naive Bayes spam 분류, logistic regression, Keras와 MNIST Dense network
- 2026.07.13: 거리, hierarchical clustering, MDS, KMeans, CNN, padding, pooling, Dropout
- 2026.07.14: NLP, 형태소·token·불용어, BoW·N-gram·TF-IDF·Word2Vec, 감성 분류
- 2026.07.15: 《토지》 Word2Vec 학습·저장·불러오기 코드, 유사도·WordCloud, Bayesian filter 초안
- 2026.07.16: Bayesian filter 완성, 사전 학습 model, VGG16 image prediction
- 2026.07.20: 데이터 수집 복습, 소득 다중회귀, iris SVM, train 기준 scaling
- 2026.07.21: 선호도 KNN, 과적합·일반화, K-fold, sonar 10-fold 신경망 평가
- 2026.07.22: Fashion MNIST softmax 분류, Seaborn, 호텔 만족도 Decision Tree와 특성 중요도


#### \# AI, Machine Learning, Deep Learning
- AI(Artificial Intelligence)
사람의 지능적인 판단·학습·문제 해결을 컴퓨터로 구현하려는 가장 넓은 범위다.

- Machine Learning
AI의 하위 분야로, 사람이 모든 규칙을 직접 작성하는 대신 데이터에서 패턴을 학습해 예측이나 분류에 사용한다.

- Deep Learning
Machine Learning의 하위 분야로, 여러 layer를 가진 신경망을 이용해 복잡한 표현을 학습한다.

관계는 다음과 같다.

AI -\> Machine Learning -\> Deep Learning

Deep Learning은 Machine Learning과 완전히 별개의 기술이 아니라 Machine Learning 안에서 신경망을 깊게 구성한 접근이다.


#### \# 학습 방식
- 지도 학습(Supervised Learning)
feature와 정답 label을 함께 주고 둘의 관계를 학습한다.

대표 문제는 회귀와 분류다.

- 비지도 학습(Unsupervised Learning)
정답 label 없이 데이터 사이의 구조·거리·유사성을 찾아낸다.

대표 문제는 군집이다.

- 강화 학습(Reinforcement Learning)
agent가 environment와 상호작용하면서 reward를 크게 만드는 행동 정책을 학습한다.

이번 수업의 실제 Python 실습은 지도 학습과 비지도 학습이 중심이었고, 강화 학습은 전체 분류를 이해하기 위한 이론 범위였다.


#### \# 회귀, 분류, 군집
| 문제 유형 | 예측 대상 | 수업 예시 | 대표 평가 |
| --- | --- | --- | --- |
| 회귀(Regression) | 연속된 숫자 | 자동차 연비, 소득 | R², MSE |
| 분류(Classification) | 정해진 범주 | 생존 여부, 암 분류, 붓꽃 종류, 의류 종류 | accuracy, precision, recall, F1, ROC/AUC |
| 군집(Clustering) | 정답 없이 만들어진 그룹 | 음식 거리, 도매 고객 그룹 | 거리, cluster 해석 |

회귀와 분류는 정답 label을 사용하지만, 군집의 cluster 번호는 원래 정답이 아니라 algorithm이 만든 group ID다.


#### \# Machine Learning 기본 용어
- sample(row)
데이터 한 건이다.

- feature(독립 변수)
model이 예측할 때 입력으로 사용하는 특성이다.

- label 또는 target(종속 변수)
model이 맞히려는 정답이다.

- model
feature와 label 사이의 규칙을 학습한 객체다.

- parameter
model이 학습 과정에서 데이터로부터 결정하는 값이다. 선형회귀의 계수와 절편, 신경망의 weight가 대표적이다.

- hyperparameter
학습 전에 사람이 정하는 설정이다. KNN의 K, Decision Tree의 최대 깊이, 신경망의 epoch 등이 대표적이다.

- fit
train data에서 규칙이나 통계를 학습하는 과정이다.

- predict
학습한 model로 새로운 feature의 결과를 예측하는 과정이다.

- evaluate 또는 score
예측 결과와 실제 label을 비교해 성능을 계산하는 과정이다.


#### \# Machine Learning 모델의 기본 생명주기
대부분의 실습은 다음 흐름을 공유한다.

데이터 수집 -\> 구조 확인 -\> 전처리 -\> feature/label 분리 -\> train/test 분리 -\> train 기준 변환 -\> model 생성 -\> fit -\> predict -\> evaluate -\> 결과 해석

대표적인 scikit-learn 흐름은 다음과 같다.

```python
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

x_train, x_test, y_train, y_test = train_test_split(
    x,
    y,
    test_size=0.3,
    random_state=42,
)

scaler = StandardScaler()
x_train_scaled = scaler.fit_transform(x_train)
x_test_scaled = scaler.transform(x_test)

model.fit(x_train_scaled, y_train)
prediction = model.predict(x_test_scaled)
```

중요한 점은 test data를 model 학습뿐 아니라 전처리 통계 학습에도 사용하지 않는 것이다.


#### \# 데이터 탐색과 전처리
Model을 만들기 전에 입력 data의 구조와 품질을 먼저 확인해야 한다.

- `head()`: 실제 행 모양 확인
- `info()`: 행 수, 결측 여부, 자료형 확인
- `describe()`: 수치형·범주형 기초 통계 확인
- `isnull().sum()`: column별 결측 개수 확인
- `duplicated().sum()`: 중복 행 확인
- `value_counts()`: 범주별 개수와 class 불균형 확인
- histogram·boxplot·scatter plot: 분포·이상치·관계 확인

결측치는 무조건 평균으로 채우거나 삭제하는 것이 아니라 column의 의미와 model 목적에 따라 처리한다. `auto-mpg`에서는 문자열 `?`를 결측값으로 바꾸고 `horsepower`를 숫자로 변환한 뒤 평균으로 채웠다. Titanic 실습에서는 결측이 많은 `deck` column을 제거하고 `embarked`는 최빈값으로 대체했다.

자료형도 확인해야 한다. 숫자처럼 보이는 문자열, 범주형 문자열, header 유무가 잘못되면 model 입력 배열이 예상과 달라진다.


#### \# train, validation, test
- train data
model의 parameter를 학습하는 데이터다.

- validation data
학습 중 model·hyperparameter를 비교하고 과적합 여부를 관찰하는 데이터다.

- test data
최종적으로 선택한 model의 일반화 성능을 확인하는 데이터다.

같은 test data로 hyperparameter를 고르고 다시 그 test data로 최종 성능을 말하면 test가 model 선택에 사용되어 평가가 낙관적으로 치우칠 수 있다.


#### \# 데이터 누수(Data Leakage)
Data Leakage는 원래 학습 과정에서 알면 안 되는 test 정보가 전처리나 model 선택에 섞이는 문제다.

잘못된 순서 : 전체 데이터에 scaler fit -\> train/test split

올바른 순서 : train/test split -\> train에 scaler fit -\> test에는 같은 scaler로 transform

2026.07.09의 일부 SVM·KNN·Decision Tree 코드는 전체 feature를 먼저 표준화한 뒤 split하여 leakage가 생길 수 있었다. 2026.07.20의 iris SVM에서는 먼저 split하고 train에만 `StandardScaler.fit()`을 적용해 이 순서를 바로잡았다.


#### \# 표준화와 Min-Max Scaling
- StandardScaler
각 feature를 평균 0, 표준편차 1에 가까운 scale로 변환한다.

```text
z = (x - 평균) / 표준편차
```

평균과 표준편차를 사용하므로 이상치에 영향을 받지 않는 방법은 아니다.

- Min-Max Scaling
최솟값을 0, 최댓값을 1에 맞춘다.

```text
scaled = (x - 최솟값) / (최댓값 - 최솟값)
```

KNN·SVM처럼 거리나 margin이 feature scale의 영향을 받는 algorithm에서는 scaling이 중요하다. Decision Tree는 값의 크기 순서와 분기 기준을 사용하므로 일반적으로 scaling이 필수는 아니다.


#### \# 범주형 데이터 Encoding
Model은 문자열 category를 그대로 계산할 수 없으므로 숫자 표현으로 바꿔야 한다.

- One-hot encoding
각 category를 별도 column으로 만들고 해당 여부를 0/1로 표시한다. Titanic의 `sex`, `embarked`를 `get_dummies()`로 변환했다.

- Label encoding
각 class에 정수 번호를 붙인다. iris 종 label과 sonar의 R/M label을 숫자로 바꿀 때 사용했다.

- One-hot label
다중 class 정답 하나를 `[0, 0, 1, 0, ...]`처럼 표현한다. categorical cross-entropy와 함께 사용할 수 있다.

Label encoding의 숫자 크기는 class 사이의 실제 순서나 거리라는 뜻이 아니다. 특히 nominal category를 일반 수치 feature처럼 넣으면 model이 잘못된 순서를 학습할 수 있으므로 목적에 맞는 encoding을 선택한다.


#### \# 선형회귀(Linear Regression)
선형회귀는 feature와 연속 label 사이의 관계를 직선 또는 평면 형태로 학습한다.

단순 선형회귀는 feature가 하나다.

```text
y = wx + b
```

다중 선형회귀는 feature가 여러 개다.

```text
y = w1x1 + w2x2 + ... + b
```

2026.07.08에는 `auto-mpg.csv`에서 `weight`로 `mpg`를 예측하고, 이후 `cylinders`, `horsepower`, `weight`를 함께 사용하는 다중회귀로 확장했다.

2026.07.20에는 `age`, `experience`로 `income`을 예측하는 다중회귀를 다시 실습했다.

```python
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score

model = LinearRegression()
model.fit(x_train, y_train)

prediction = model.predict(x_test)
r2 = r2_score(y_test, prediction)
mse = mean_squared_error(y_test, prediction)
```


#### \# R²와 MSE
- R²(Coefficient of Determination)
실제 label의 변화를 model이 얼마나 설명하는지 나타낸다. 1에 가까울수록 설명력이 높지만, test에서 음수가 나올 수도 있다.

- MSE(Mean Squared Error)
실제값과 예측값 차이를 제곱해 평균 낸 값이다. 낮을수록 오차가 작다.

```text
MSE = Σ(실제값 - 예측값)² / 데이터 개수
```

R²가 높다고 인과관계가 증명되는 것은 아니며, MSE는 label 단위의 제곱에 영향을 받는다.


#### \# 상관관계와 회귀의 차이
상관계수는 두 변수가 함께 움직이는 방향과 선형적 강도를 요약한다.

- 1에 가까움: 강한 양의 선형 관계
- -1에 가까움: 강한 음의 선형 관계
- 0에 가까움: 선형 관계가 약함

상관관계가 있다고 인과관계가 증명되는 것은 아니다. 숨은 변수, 표본 선택, 우연한 관계가 있을 수 있다. 회귀도 관측 data에 맞는 예측 관계를 학습하는 방법이지 그 자체로 원인과 결과를 확정하는 도구는 아니다.

Scatter plot·pairplot·correlation heatmap은 feature 후보와 이상한 관계를 탐색하는 도구이며, test 성능 평가를 대신하지 않는다.


#### \# 분류 결과와 Confusion Matrix
Binary classification의 결과는 네 가지로 나눈다.

| 구분 | 의미 |
| --- | --- |
| TP | 실제 Positive를 Positive로 예측 |
| TN | 실제 Negative를 Negative로 예측 |
| FP | 실제 Negative를 Positive로 잘못 예측 |
| FN | 실제 Positive를 Negative로 잘못 예측 |

True와 False는 예측이 맞았는지를 뜻하고, Positive와 Negative는 model이 어느 class로 판단했는지를 뜻한다.


#### \# Accuracy, Precision, Recall, F1
- Accuracy
전체 예측 중 맞힌 비율이다.

```text
Accuracy = (TP + TN) / (TP + TN + FP + FN)
```

- Precision
Positive라고 예측한 것 중 실제 Positive인 비율이다. FP의 비용이 클 때 중요하다.

```text
Precision = TP / (TP + FP)
```

- Recall
실제 Positive 중 model이 찾아낸 비율이다. FN의 비용이 클 때 중요하다.

```text
Recall = TP / (TP + FN)
```

- F1 score
Precision과 Recall의 조화평균이다.

```text
F1 = 2 × Precision × Recall / (Precision + Recall)
```

class가 불균형하면 accuracy만으로 model을 평가하기 어렵다. 어떤 오류가 더 위험한지는 실제 업무 목적에 따라 다르다.


#### \# ROC와 AUC
분류 model이 출력한 확률에 threshold를 적용하면 class가 결정된다.

ROC curve는 threshold를 바꿨을 때 TPR과 FPR이 어떻게 변하는지 보여 준다.

- TPR(True Positive Rate) = Recall
- FPR(False Positive Rate) = FP / (FP + TN)
- AUC는 ROC curve 아래 면적이다.

AUC가 높아도 실제 서비스에서 사용할 threshold가 자동으로 결정되는 것은 아니다. FP와 FN의 비용을 함께 고려해야 한다.


#### \# SVM(Support Vector Machine)
SVM은 class 사이의 margin이 가장 큰 decision boundary를 찾는 분류 algorithm이다.

- support vector
경계에 가장 가까워 margin을 결정하는 sample이다.

- kernel
원래 공간에서 직선으로 나누기 어려운 데이터를 다른 특징 공간에서 분리할 수 있게 계산하는 방법이다.

- C
오분류 허용과 margin 폭의 균형을 조절한다.

- gamma
RBF kernel에서 한 sample의 영향 범위를 조절한다.

```python
from sklearn.svm import SVC

model = SVC(kernel="rbf", C=1, gamma=0.1, probability=True)
model.fit(x_train_scaled, y_train)
prediction = model.predict(x_test_scaled)
```

수업에서는 Titanic과 iris data에 SVM을 적용했다. 2026.07.20의 iris 실습은 split 뒤 train 기준으로 scaling한다는 점이 중요한 발전이었다.


#### \# KNN(K-Nearest Neighbors)
KNN은 새로운 sample과 가까운 K개 이웃을 찾아 다수결로 class를 결정한다.

진행 순서 : 거리 계산 -\> 가까운 순서 정렬 -\> K개 선택 -\> class vote -\> 예측

- K가 너무 작으면 주변 noise에 민감해 과적합하기 쉽다.
- K가 너무 크면 서로 다른 class의 경계가 지나치게 부드러워질 수 있다.
- 짝수 K는 vote가 동점이 될 수 있어 binary classification에서는 홀수를 자주 사용한다.
- 거리 기반이므로 feature scale을 맞추는 것이 중요하다.

2026.07.21에는 14행의 선호도 data에서 K=1, 3, 5, 7, 9를 비교했다. 같은 작은 test set으로 K를 고르고 다시 평가하면 선택 편향이 생길 수 있다는 점을 함께 알아야 한다.

이 실습은 전체 data의 column별 min/max를 계산한 뒤 train/test를 나누므로 preprocessing leakage가 있다. 실제 평가에서는 먼저 split하고 train subset의 min/max만 학습해 test를 변환해야 한다.

KNN의 K는 이웃 수이고, K-fold의 K는 데이터를 나누는 fold 수다.


#### \# Decision Tree
Decision Tree는 feature에 대한 질문을 반복해 data를 나누고 leaf에서 class를 결정한다.

- root node
첫 번째 분기점이다.

- internal node
중간 질문이다.

- leaf node
최종 예측 결과다.

- impurity
한 node 안에 class가 얼마나 섞여 있는지 나타낸다.

- entropy와 Gini
분할 전후의 불순도를 계산하는 대표 기준이다.

- information gain
분할로 impurity가 얼마나 줄었는지를 나타낸다.

Tree가 너무 깊어지면 train data의 세부 noise까지 외워 과적합할 수 있다. `max_depth`, `min_samples_split`, `min_samples_leaf` 등으로 복잡도를 조절할 수 있다.

```python
from sklearn.tree import DecisionTreeClassifier

model = DecisionTreeClassifier(max_depth=5, random_state=42)
model.fit(x_train, y_train)
prediction = model.predict(x_test)
```


#### \# 특성 중요도(Feature Importance)
Decision Tree의 `feature_importances_`는 분기 과정에서 각 feature가 impurity 감소에 기여한 정도를 나타낸다.

```python
importance = model.feature_importances_
```

값이 크다고 인과관계가 증명되는 것은 아니다. 서로 비슷한 feature가 많으면 중요도가 나뉘거나 특정 feature에 몰릴 수 있다.

2026.07.22 호텔 만족도 실습의 첨부 graph에서는 `Hotel wifi service`가 약 0.38로 가장 큰 중요도를 보였다. 그 다음은 `Departure/Arrival convenience` 약 0.15, `Common Room entertainment` 약 0.13, `Hotel location` 약 0.11 순이었다. 이는 해당 학습 data와 해당 tree의 분기 기여도다.


#### \# Ensemble: Voting, Bagging, Boosting
여러 model을 결합해 하나의 예측을 만드는 방법을 ensemble이라고 한다.

- Voting
서로 다른 model의 class 다수결(hard voting)이나 확률 평균(soft voting)을 이용한다.

- Bagging
여러 sample 묶음으로 model을 병렬 학습하고 결과를 결합한다. Random Forest가 대표적이다.

- Boosting
앞 model이 틀린 sample에 더 집중하면서 약한 학습기를 순차적으로 결합한다. AdaBoost·Gradient Boosting·XGBoost 등이 대표적이다.


#### \# Text를 숫자로 바꾸는 이유
Machine Learning model은 문자열 자체가 아니라 숫자 feature를 계산한다. 따라서 text를 token으로 나누고 vector로 변환해야 한다.

진행 순서 : text -\> tokenization -\> vocabulary -\> vector -\> model fit -\> predict


#### \# CountVectorizer와 Bag of Words
Bag of Words(BoW)는 문서 안에서 각 단어가 몇 번 등장했는지를 vector로 표현한다.

```python
from sklearn.feature_extraction.text import CountVectorizer

texts = ["오늘 날씨 좋다", "오늘 공부 좋다"]
vectorizer = CountVectorizer()
x = vectorizer.fit_transform(texts)

print(vectorizer.get_feature_names_out())
print(x.toarray())
```

BoW는 구현이 단순하고 분류 입력으로 쓰기 좋지만, 일반적으로 단어 순서와 긴 문맥을 직접 보존하지 않는다.

새 문장을 예측할 때는 train에서 만든 vocabulary를 유지해야 하므로 `fit_transform()`이 아니라 기존 vectorizer의 `transform()`을 사용한다.


#### \# Sparse Matrix
Text vocabulary가 커지면 대부분의 문서에는 등장하지 않는 단어가 많아 0이 매우 많은 matrix가 된다.

Sparse Matrix는 0이 아닌 위치와 값만 중심으로 저장해 메모리를 절약한다. 작은 예시에서는 `.toarray()`로 확인할 수 있지만, 큰 corpus를 무조건 dense array로 바꾸면 메모리를 많이 사용한다.


#### \# Naive Bayes Text 분류
Naive Bayes는 class가 주어졌을 때 feature가 나타날 조건부 확률을 이용해 class를 예측한다.

수업에서는 한국어 mail 제목을 형태소로 나누고 CountVectorizer로 sparse vector를 만든 뒤 `MultinomialNB`로 일반·스팸을 분류했다.

```python
from sklearn.naive_bayes import MultinomialNB

model = MultinomialNB()
model.fit(x_train_vector, y_train)
prediction = model.predict(x_test_vector)
```

Naive라는 이름은 feature들이 class 조건에서 서로 독립이라는 단순한 가정을 뜻한다. 실제 text의 단어들은 완전히 독립적이지 않지만, 단어 빈도 기반 분류에서 유용하게 동작할 수 있다.


#### \# Logistic Regression
Logistic Regression은 이름에 Regression이 들어가지만 분류에 사용하는 model이다.

선형 결합 결과를 sigmoid 또는 다중 class 확률로 바꾸고, 가장 적합한 class를 선택한다.

2026.07.10에는 iris의 네 feature를 표준화하고 Logistic Regression으로 세 종을 분류했다.

```python
from sklearn.linear_model import LogisticRegression

model = LogisticRegression(max_iter=1000)
model.fit(x_train_scaled, y_train)
probability = model.predict_proba(x_test_scaled)
prediction = model.predict(x_test_scaled)
```


#### \# NLP 기본 용어
- corpus
분석에 사용하는 전체 text 집합이다.

- morphology
단어를 의미를 가진 최소 단위인 형태소로 분석하는 관점이다.

- token
분석을 위해 나눈 text 단위다.

- tokenization
문장을 token 목록으로 나누는 과정이다.

- stopword
자주 나오지만 현재 분석 목적에는 정보량이 적어 제외할 단어다.

- vocabulary
vectorizer나 embedding model이 알고 있는 token 목록이다.

한국어는 조사·어미·복합어 처리가 필요하므로 KoNLPy의 Okt·Komoran 같은 형태소 분석기를 사용했다. 개인 컴퓨터의 `JAVA_HOME` 절대 경로는 환경마다 다르므로 총정리에 고정값으로 옮기지 않는다.


#### \# N-gram, TF-IDF, Word2Vec
| 방식 | 표현 값 | 장점 | 한계 |
| --- | --- | --- | --- |
| BoW | 단어 출현 횟수 | 단순하고 해석하기 쉬움 | 순서·의미 관계를 직접 보존하지 않음 |
| N-gram | 연속된 N개 token의 횟수 | 짧은 순서를 반영 | vocabulary 차원이 커짐 |
| TF-IDF | 문서별 단어 중요도 | 모든 문서에 흔한 단어의 가중치를 낮춤 | 의미 유사성을 직접 학습하지 않음 |
| Word2Vec | dense word vector | 주변 문맥이 비슷한 단어를 가까이 표현 | 학습 corpus와 설정에 영향을 받음 |

BoW와 CBOW는 이름이 비슷하지만 다르다.

- BoW는 문서를 단어 count로 표현하는 방식이다.
- CBOW는 주변 단어로 중심 단어를 예측하는 Word2Vec 학습 방식이다.


#### \# Sequence와 pad_sequences
문장을 token 번호의 순서로 다루는 model은 sample마다 token 개수가 다르면 같은 batch tensor로 묶기 어렵다. `pad_sequences()`는 짧은 sequence에 padding 값을 넣거나 긴 sequence를 잘라 길이를 맞춘다.

```python
from keras.utils import pad_sequences

sequences = [[1, 5, 9], [2, 4], [7, 8, 3, 6]]
padded = pad_sequences(sequences, maxlen=4, padding="pre")
```

Padding은 문장의 의미를 새로 만드는 것이 아니라 계산 가능한 동일 길이 배열을 만드는 처리다. 수업에서는 이론과 함수 역할을 다뤘고, padding sequence를 이용한 별도 end-to-end model 결과는 보존되지 않았다.


#### \# 영화 리뷰 감성 MLP 분류
2026.07.14에는 30개의 영화 review와 Positive/Negative label을 사용했다.

진행 순서 : review text -\> CountVectorizer BoW -\> MLPClassifier fit -\> 새 문장 transform -\> 감성 class predict

```python
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.neural_network import MLPClassifier

vectorizer = CountVectorizer()
x = vectorizer.fit_transform(texts)

model = MLPClassifier(random_state=42, max_iter=1000)
model.fit(x, labels)

new_x = vectorizer.transform(new_texts)
prediction = model.predict(new_x)
```

이 실습의 입력은 Word2Vec vector가 아니라 CountVectorizer의 sparse BoW다. 새 문장 5개의 embedded prediction text는 남아 있지만 별도 accuracy·probability와 현재 환경 재실행 결과는 보존되지 않았다.


#### \# Word2Vec
Word2Vec은 주변 문맥에서 단어의 dense vector를 학습한다.

학습 뒤에는 vocabulary, 개별 token vector, 단어 사이 cosine similarity, 유사 단어를 확인할 수 있다.

```python
from gensim.models import Word2Vec

model = Word2Vec(
    sentences=token_sentences,
    vector_size=100,
    window=5,
    min_count=2,
)

similar_words = model.wv.most_similar("사람")
```

2026.07.14에는 《토지》 text를 정제하고 형태소 분석해 Word2Vec 입력을 준비했다. 이 날짜의 model 저장 부분은 주석 처리되어 있었다.

2026.07.15 날짜 노트에는 Word2Vec 생성·save·load·similarity·WordCloud 코드가 작성되어 있다. 날짜 노트 판본은 `dataOut + 'toji.tokens'`를 `LineSentence`에 직접 전달한다.

반면 독립 `toji-word2vec.py` 판본은 `dataOut/toji.wakati`를 저장한 뒤 `LineSentence(wakati_file)`로 경로가 빠진 filename만 읽는다. 현재 작업 directory에 별도 `toji.wakati`가 없다면 model 학습 전에 실패할 수 있다. 두 코드는 서로 다른 판본이므로 하나의 실행 결과로 합치지 않는다.

현재 자료에는 `toji.model`과 실제 유사도 출력·WordCloud 파일이 남아 있지 않다. 따라서 코드가 있다는 사실과 model artifact가 존재한다는 주장은 구분해야 한다.


#### \# WordCloud 해석
WordCloud는 전달받은 단어별 수치를 글자 크기로 표현한다.

Word2Vec 유사도 값을 WordCloud에 전달했다면 크게 보이는 단어는 기준 단어와 embedding 방향이 더 비슷하다는 뜻이다. corpus에서 가장 많이 등장했다거나 분류에 가장 중요한 단어라는 뜻은 아니다.


#### \# Bayesian Filter
Bayesian Filter는 token이 각 category에서 얼마나 자주 등장했는지 세고, 새로운 text가 어느 category에 속할 확률이 큰지 비교한다.

핵심 요소는 다음과 같다.

- category prior: 전체 문서 중 해당 category의 비율
- likelihood: 해당 category에서 token이 나타날 가능성
- posterior score: prior와 token likelihood를 결합한 score
- Laplace smoothing: 처음 보는 token 때문에 전체 확률이 0이 되는 것을 방지

2026.07.15 날짜 노트의 `BayesianFilter`는 `increase_word()`와 `sample()`이 `pass`인 초안이었다. 현재 독립 `bayes_test.py`에는 count·category probability·Laplace smoothing·log score·predict가 구현되어 있고, 2026.07.16 날짜 노트에도 완성된 분류 흐름이 기록되어 있다. 따라서 07.15 날짜 기록은 초안, 현재 독립 source와 07.16 날짜 기록은 완성 판본으로 구분한다.

40행 mail data는 `광고`와 `일반`이 각각 20행이었지만, 별도 accuracy·confusion matrix가 없으므로 작은 예제의 예측 문장만으로 일반화 성능을 단정하지 않는다.


#### \# 신경망(Neural Network)
신경망은 입력을 여러 layer의 weight·bias·activation을 통과시켜 예측한다.

- input layer
feature를 받는다.

- hidden layer
입력을 조합해 중간 표현을 만든다.

- output layer
문제에 맞는 예측 형태를 만든다.

- weight와 bias
학습 과정에서 조정되는 parameter다.

- activation function
선형 결합에 비선형성을 추가한다.

- loss function
예측과 정답 차이를 학습 가능한 숫자로 계산한다.

- optimizer
loss를 줄이는 방향으로 parameter를 갱신한다.

- epoch
전체 train data를 한 번 학습하는 단위다.

- batch
한 번의 parameter 갱신에 사용하는 sample 묶음이다.


#### \# Keras Sequential 모델
Keras의 대표 흐름은 model 구성 -\> compile -\> fit -\> evaluate -\> predict다.

```python
from keras import Sequential
from keras.layers import Dense

model = Sequential([
    Dense(128, activation="relu", input_shape=(784,)),
    Dense(10, activation="softmax"),
])

model.compile(
    optimizer="adam",
    loss="categorical_crossentropy",
    metrics=["accuracy"],
)

history = model.fit(x_train, y_train, epochs=5, validation_split=0.3)
score = model.evaluate(x_test, y_test)
```

`compile()`은 loss·optimizer·metric을 설정하는 단계다. 일반적인 프로그램 compile처럼 독립 실행 파일이 만들어졌다는 뜻은 아니다.


#### \# Gradient Descent와 Optimizer
신경망 학습은 예측값과 정답의 loss를 계산하고, loss가 작아지는 방향으로 weight와 bias를 반복 갱신한다.

Gradient는 각 parameter가 변할 때 loss가 어느 방향으로 얼마나 바뀌는지를 나타낸다. Gradient Descent는 그 반대 방향으로 parameter를 이동시킨다.

```text
새 parameter = 기존 parameter - learning rate × gradient
```

- learning rate가 너무 크면 최솟값을 지나치거나 학습이 불안정할 수 있다.
- 너무 작으면 학습이 매우 느리거나 충분히 이동하지 못할 수 있다.
- Adam·RMSprop 같은 optimizer는 gradient의 크기와 누적 정보를 이용해 갱신 방식을 조절한다.

Keras의 `fit()`이 반환하는 History에는 epoch별 loss·metric이 들어갈 수 있다. History graph는 학습 추세와 과적합 후보를 관찰하는 자료이고, test metric이나 저장된 model file과는 다른 artifact다.


#### \# Activation Function
- ReLU
음수는 0, 양수는 그대로 전달한다. hidden layer에서 자주 사용한다.

```text
ReLU(x) = max(0, x)
```

- Sigmoid
값을 0~1 사이로 바꾼다. binary classification output에 사용할 수 있다.

- Softmax
여러 class score를 합이 1인 분포로 변환한다. multi-class classification output에 사용한다.

Softmax의 가장 큰 값은 model이 가장 가능성이 높다고 판단한 class지만, 실제 정답을 보장하지 않는다.


#### \# Loss Function과 Label 형태
- binary cross-entropy
binary classification에서 sigmoid output과 함께 사용한다.

- categorical cross-entropy
one-hot encoded label과 multi-class softmax output에 사용한다.

- sparse categorical cross-entropy
정수 class label을 그대로 사용하는 multi-class softmax 문제에서 사용할 수 있다.

One-hot encoding은 모든 신경망에서 무조건 필요한 것이 아니라 loss와 label 표현 방식에 따라 달라진다.


#### \# MNIST Dense Network
MNIST는 0~9 손글씨 숫자 grayscale image data다.

- train image: 60,000개
- test image: 10,000개
- image 크기: 28×28
- class: 10개

Dense network에서는 28×28 image를 784개 값으로 펼치고 0~1로 정규화한다.

원본 코드의 `744 = 28 * 28` 주석은 산술 오기이며 올바른 값은 784다.

수업에서는 hidden layer 수와 `rmsprop`·`adam`, activation 조합을 바꿔 여러 model을 구성했다. 학습 History를 읽는 코드와 CSV·graph 저장 호출이 있었지만 실제 결과 파일은 남아 있지 않았다.


#### \# CNN(Convolutional Neural Network)
Dense network는 image를 한 줄로 펼치므로 pixel의 2차원 이웃 구조를 직접 사용하기 어렵다.

CNN은 작은 filter를 image 위로 이동시키며 지역적 특징을 추출한다.

- convolution
filter와 입력의 부분 영역을 계산해 feature map을 만든다.

- filter 또는 kernel
edge·shape·texture 같은 지역 패턴을 학습하는 작은 weight 묶음이다.

- stride
filter가 한 번에 이동하는 칸 수다.

- padding
입력 경계에 값을 덧붙여 출력 크기와 경계 정보 손실을 조절한다.

- pooling
feature map을 요약해 공간 크기와 계산량을 줄인다.

```python
from keras import Sequential
from keras.layers import Conv2D, Dense, Flatten, MaxPooling2D

model = Sequential([
    Conv2D(32, kernel_size=(3, 3), activation="relu", input_shape=(28, 28, 1)),
    MaxPooling2D(pool_size=(2, 2)),
    Flatten(),
    Dense(128, activation="relu"),
    Dense(10, activation="softmax"),
])
```

2026.07.13의 `cnnPreTest.py`는 layer를 구성하고 model 정보를 출력하지만 compile·fit·evaluate는 하지 않는다. CNN 구조 코드와 학습 완료 model은 같은 것이 아니다.


#### \# Dropout
Dropout은 train 중 일부 neuron의 출력을 무작위로 제외해 특정 연결에 지나치게 의존하는 것을 줄이는 과적합 완화 방법이다.

```python
from keras.layers import Dropout

model.add(Dense(128, activation="relu"))
model.add(Dropout(0.3))
```

Keras에서는 evaluation·prediction 시 Dropout이 framework에 의해 비활성화된다. test할 때 dropout rate를 1로 바꾸는 방식이 아니다.

Dropout을 추가했다고 test accuracy가 반드시 높아지는 것은 아니다. data, model 크기, 학습 상태를 함께 비교해야 한다.


#### \# 군집(Clustering)
군집은 정답 label 없이 비슷한 sample을 group으로 묶는 비지도 학습이다.

군집 결과의 번호 0, 1, 2 등은 algorithm이 붙인 ID다. 번호 자체에 좋음·나쁨 또는 실제 class 의미가 정해져 있지 않으므로 각 cluster의 평균·개수·대표 특성을 보고 해석해야 한다.


#### \# 거리와 유사도
- Euclidean distance
두 점 사이의 직선거리다. 작을수록 가깝다.

```text
distance = √Σ(xi - yi)²
```

- cosine similarity
vector의 길이보다 방향이 얼마나 비슷한지를 본다. 1에 가까울수록 같은 방향이다.

2026.07.13 원본의 음식 거리 표에 있는 3·4·12·28 등의 일부 값은 실제 Euclidean distance가 아니라 거리의 제곱값과 대응했다. 총정리에서는 거리와 거리 제곱을 구분한다.


#### \# Hierarchical Clustering과 Dendrogram
Hierarchical Clustering은 가까운 sample이나 cluster를 단계적으로 합쳐 tree 구조를 만든다.

- single linkage
두 cluster에서 가장 가까운 두 점의 거리를 기준으로 합친다.

- dendrogram
어떤 sample·cluster가 어느 거리에서 합쳐졌는지 tree 형태로 보여 준다.

작은 음식 속성 data에서는 `pdist()`로 거리 vector를 만들고 `linkage()`와 dendrogram으로 결합 순서를 확인했다.


#### \# MDS(Multidimensional Scaling)
MDS는 sample 사이의 거리 관계가 저차원 좌표에서도 최대한 유지되도록 배치하는 방법이다.

MDS graph에서 가까운 점은 원래 거리에서도 상대적으로 가까움을 의미한다. MDS는 시각화·embedding 방법이며, 그 자체가 정답 cluster를 만드는 algorithm은 아니다.


#### \# KMeans
KMeans는 미리 정한 K개의 중심을 반복적으로 갱신하며 sample을 가장 가까운 중심에 할당한다.

진행 순서 : 중심 초기화 -\> 가장 가까운 중심에 할당 -\> cluster별 평균으로 중심 이동 -\> 변화가 작을 때까지 반복

```python
from sklearn.cluster import KMeans

model = KMeans(n_clusters=5, random_state=42, n_init=10)
cluster_ids = model.fit_predict(x_scaled)
```

2026.07.13에는 2차원 점 10개를 cluster 2개로 묶고, 도매 고객 440행의 6개 구매액 feature를 표준화해 5개 cluster로 나눴다.

KMeans의 cluster ID는 정답 label이 아니며, `Channel`·`Region`과 cluster 결과를 혼동하지 않는다.


#### \# 사전 학습 모델(Pretrained Model)
사전 학습 model은 대규모 dataset으로 미리 학습된 parameter를 불러와 사용하는 model이다.

- pretrained inference
기존 model을 그대로 불러와 새로운 입력을 예측한다.

- transfer learning
기존 parameter를 활용하되 새 문제에 맞게 layer를 바꾸거나 일부를 다시 학습한다.

- fine-tuning
사전 학습 parameter 일부까지 작은 learning rate로 다시 조정한다.

수업의 VGG16 실습은 사전 학습 weight를 불러와 ImageNet class를 예측하는 inference가 중심이었다. 새 dataset으로 layer를 교체해 다시 학습하는 transfer learning 전체 실습은 아니었다.


#### \# VGG16 Image Prediction
VGG16 입력 처리 흐름은 다음과 같다.

image load -\> 224×224 resize -\> array 변환 -\> batch 차원 추가 -\> `preprocess_input` -\> `predict` -\> `decode_predictions`

```python
from keras.applications.vgg16 import VGG16, decode_predictions, preprocess_input
from keras.utils import img_to_array, load_img

model = VGG16(weights="imagenet")
image = load_img(filename, target_size=(224, 224))
x = img_to_array(image)
x = x.reshape((1, 224, 224, 3))
x = preprocess_input(x)

prediction = model.predict(x)
result = decode_predictions(prediction, top=10)[0]
```

2026.07.16에는 고양이·여우·강아지·토끼 image에 대한 top-10 probability graph 네 개가 실제 첨부로 남아 있다.

- 고양이 graph: tiger cat 약 30%, Egyptian cat 약 25%, tabby 약 16%
- 여우 graph: red fox 약 95%
- 강아지 graph: Labrador retriever 약 65%, kuvasz 약 26%
- 토끼 graph: hare 약 98%

이 graph들은 prediction 결과를 시각화한 artifact가 존재한다는 강한 근거다. 하지만 model download 시점, 전체 console output, prediction CSV, 현재 환경에서의 재실행 성공까지 증명하지는 않는다.


#### \# 과적합과 일반화
- 과적합(Overfitting)
train data에서는 매우 잘 맞지만 새로운 data에서는 성능이 떨어지는 상태다.

- 일반화(Generalization)
학습에 사용하지 않은 data에서도 규칙이 유지되는 능력이다.

과적합을 줄이기 위한 방법에는 다음이 있다.

- train/validation/test 분리
- cross validation
- 적절한 model 복잡도
- Decision Tree 깊이 제한
- Dropout·regularization
- 더 다양하고 충분한 data
- leakage 없는 전처리

train accuracy가 높다는 사실만으로 좋은 model이라고 판단하지 않는다.


#### \# Holdout과 K-fold Cross Validation
- Holdout
전체 data를 train/test로 한 번 나눈다. 간단하고 빠르지만 어느 sample이 test에 들어갔는지에 따라 결과가 달라질 수 있다.

- K-fold
전체 data를 K개 fold로 나눈 뒤, 한 fold를 test로 두고 나머지를 train으로 사용하는 평가를 K번 반복한다.

5-fold라면 각 sample은 한 번 test에 들어가고 다섯 번의 metric을 얻는다.

```text
1회: fold 1 test, 나머지 train
2회: fold 2 test, 나머지 train
...
5회: fold 5 test, 나머지 train
```

2026.07.21 첨부 그림은 5-fold 구조를 보여 주지만 실제 sonar 코드는 `n_splits=10`인 10-fold였다.


#### \# Stratified K-fold
Stratified K-fold는 각 fold의 class 비율이 전체 data와 비슷하도록 나눈다. 분류 문제에서 특정 fold에 한 class가 지나치게 몰리는 것을 줄인다.

```python
from sklearn.model_selection import StratifiedKFold

kfold = StratifiedKFold(n_splits=10, shuffle=True, random_state=0)

for train_index, test_index in kfold.split(x, y):
    x_train, x_test = x[train_index], x[test_index]
    y_train, y_test = y[train_index], y[test_index]
```

전처리 통계를 학습해야 한다면 각 fold의 train subset에만 scaler를 fit하고 test fold에는 transform만 적용해야 한다.


#### \# Sonar 10-fold 신경망 평가
2026.07.21의 sonar data는 208행×61열이었다.

- 앞 60열: 수치 feature
- 마지막 열: R 97개, M 111개의 binary label
- fold: stratified 10-fold
- model: Dense 24 ReLU -\> Dense 10 ReLU -\> Dense 1 Sigmoid
- 학습: fold마다 새 model을 만들어 train subset으로 학습
- 평가: 각 test fold의 loss·accuracy와 평균 계산

fold별 model은 서로 다른 train subset으로 학습한 별도 model이다. 평균 accuracy는 평가 요약이지 저장된 하나의 최종 model이 아니다.

원본의 독립 `sonarTestKFold.py`는 이름·주석과 달리 실제로 `surgeryTest.csv`를 읽는 version이므로, 날짜 노트의 sonar 코드와 동일한 실행 증거로 취급하지 않는다.


#### \# Fashion MNIST
Fashion MNIST는 28×28 grayscale 의류 image를 10개 class로 분류하는 dataset이다.

class는 다음과 같다.

- T-shirt/top
- Trouser
- Pullover
- Dress
- Coat
- Sandal
- Shirt
- Sneaker
- Bag
- Ankle boot

2026.07.22 실습 흐름은 다음과 같다.

1\. train 0번째 image와 label 확인
2\. pixel 값을 255로 나눠 0~1 정규화
3\. 앞 16개 image와 class label 시각화
4\. `Flatten`으로 28×28 image를 784개 값으로 변환
5\. Dense 128 ReLU layer 두 개 구성
6\. Dense 10 Softmax output 구성
7\. sparse categorical cross-entropy와 Adam으로 compile
8\. 5 epochs 학습
9\. test loss·accuracy 평가
10\. test image 예측과 확률 graph·CSV 저장

```python
from keras import Sequential
from keras.layers import Dense, Flatten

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

첨부 그림01은 train 0번째 `Ankle boot` image와 0~255 pixel colorbar를 보여 준다.

첨부 그림02는 앞 16개 image를 4×4로 배치하고 실제 label을 표시한다.

첨부 그림03은 test image·class별 확률·예측 label·실제 label을 함께 보여 준다. 파란색은 맞은 예측, 빨간색은 틀린 예측이다. 왼쪽 아래 sample은 실제 `Sneaker`인데 `Sandal 92%`로 잘못 예측되어 빨간색으로 표시됐다.

첨부 image는 일부 prediction graph가 실제 생성됐음을 보여 주지만, 정확한 전체 test accuracy 수치와 `dataframe.csv`의 물리 존재는 별도로 확인되지 않았다.


#### \# Seaborn
Seaborn은 Matplotlib를 기반으로 통계 graph를 비교적 간단하고 보기 좋게 그리는 Python library다.

대표 기능은 다음과 같다.

- `countplot()`: 범주별 개수
- `barplot()`: 범주별 통계값 막대
- `heatmap()`: matrix·상관계수·confusion matrix
- `pairplot()`: 여러 수치 feature의 분포와 관계

```python
import seaborn as sns

sns.countplot(data=df, x="Hotel wifi service")
sns.heatmap(df_corr, annot=True, cmap="Blues")
```

Graph를 그리기 전에 결측치, 자료형, 범주의 의미를 먼저 확인해야 한다. 시각화는 data 품질 검사를 대신하지 않는다.


#### \# 호텔 만족도 Decision Tree 실습
2026.07.22에는 Europe Hotel Booking Satisfaction Score data로 호텔 만족도를 분류했다.

진행 순서 : CSV 읽기 -\> column·결측 확인 -\> countplot -\> correlation heatmap -\> feature/label 분리 -\> stratified split -\> Decision Tree 학습 -\> tree·특성 중요도 시각화 -\> accuracy·confusion matrix -\> 새 data 예측 -\> tree rule 출력

- 원본 dataset: 103,904행×17열, 빈 cell 0개
- label 구성: `neutral or dissatisfied` 58,879개, `satisfied` 45,025개
- feature: 7번째부터 16번째까지의 서비스 평가 10개
- label: 마지막 `satisfaction` column
- split: train 72,732개, test 31,172개이며 label 비율을 유지하는 stratify 사용
- model: `DecisionTreeClassifier`
- 새 예측 입력: `hotel_satisfaction_new.csv`의 2행×10 feature

원본 model 생성에는 `random_state`가 지정되어 있지 않아 같은 data를 사용해도 exact tree 구조와 feature importance의 완전한 재현을 보장할 수 없다.

첨부 graph에서 확인한 내용은 다음과 같다.

- Wi-Fi 서비스 countplot
`Hotel wifi service` 0~5의 빈도를 보여 준다. 2와 3이 각각 약 26,000개로 가장 많고, 0은 약 3,000개로 가장 적다.

- 상관계수 heatmap
`Hotel wifi service`와 `Ease of Online booking`은 약 0.72, `Common Room entertainment`와 `Cleanliness`는 약 0.69, `Stay comfort`와 `Cleanliness`는 약 0.68의 양의 상관을 보였다. 상관관계가 높다고 인과관계가 증명되는 것은 아니다.

- Decision Tree graph
root는 `Hotel wifi service <= 3.5`이며 72,732개 train sample이 표시됐다. 다음 분기에는 `Common Room entertainment`, `Hotel wifi service`, `Departure/Arrival convenience`, `Hotel location`, `Ease of Online booking` 등이 사용됐다.

- 특성 중요도 graph
`Hotel wifi service`가 약 0.38로 가장 크고, `Departure/Arrival convenience`, `Common Room entertainment`, `Hotel location` 순으로 이어졌다.

- confusion matrix
행은 실제값(Actual), 열은 예측값(Predicted)이다.

| Actual / Predicted | 0 | 1 |
| --- | ---: | ---: |
| 0 | 16,353 | 1,311 |
| 1 | 1,487 | 12,021 |

이 matrix의 전체 test sample은 31,172개이고 대각선 정답은 28,374개다. 첨부 matrix에서 계산한 accuracy는 약 91.02%다. 다만 어떤 class가 만족·불만족을 뜻하는지는 source dataset의 label 정의와 model의 class 순서를 함께 확인해야 하며, 숫자 0/1만 보고 의미를 임의로 바꾸지 않는다.

첨부 heatmap에는 `Age`가 포함되고 tree 그림은 `max_depth=2` 형태다. 이는 `Age`를 제외하고 `TREE_MAX_DEPTH=3`을 사용하는 2026.07.22 날짜 노트 코드보다, `Age`를 포함하고 최대 깊이 2를 사용하는 독립 교육 source 판본과 더 잘 대응한다. 따라서 첨부를 날짜 노트 코드의 동일 판본 실행 결과라고 단정하지 않는다.


#### \# 데이터 수집과 Machine Learning
2026.07.20에는 Python에서 배운 data 수집 경로를 ML 입력 확보 관점에서 복습했다.

- 공공데이터 Open API
- 웹 크롤링
- 직접 조사·측정
- Kaggle 같은 공개 dataset

Machine Learning 결과는 model algorithm만으로 결정되지 않는다. 수집 대상, 표본 수, label 품질, 결측치, class 불균형, 중복, 시점 차이 같은 data 품질이 model 성능에 직접 영향을 준다.


#### \# 코드, 출력, 모델, Artifact의 차이
수업 자료를 읽을 때 다음을 서로 다른 증거로 구분해야 한다.

- code 존재
`fit()`, `predict()`, `savefig()`가 작성되어 있다는 뜻이다.

- embedded output 존재
노트에 숫자·문장이 적혀 있지만 어느 code version과 환경에서 나온 것인지 추가 확인이 필요할 수 있다.

- memory model 존재
실행 중 model 객체가 학습됐을 가능성이 있지만 프로그램 종료 후 재사용 가능한 파일이라는 뜻은 아니다.

- saved artifact 존재
CSV·PNG·model file이 실제 경로에 물리적으로 남아 있는 상태다.

- 재현 실행 성공
현재 환경에서 dependency·입력 경로·code version을 맞춰 끝까지 다시 실행하고 결과를 확인한 상태다.

`model.fit()`이 있다고 학습 성공을 자동으로 확정하지 않는다.

`model.save()`가 있다고 model file 존재를 자동으로 확정하지 않는다.

`plt.savefig()`가 있다고 graph file 존재를 자동으로 확정하지 않는다.

이번 자료에서 물리적으로 확인된 대표 결과는 2026.07.16의 VGG16 probability graph 4개와 2026.07.22의 Fashion MNIST·호텔 만족도 graph 8개다.


#### \# 원본에서 주의해야 할 불일치
- 2026.07.08 독립 회귀 source의 test 개수 출력 일부는 `len(x_train)`을 사용해 label과 값이 어긋난다.
- 2026.07.09 일부 scaling code는 split 전에 전체 data로 scaler를 fit해 leakage가 생긴다.
- StandardScaler는 이상치에 영향을 받지 않는 방법이 아니다.
- 2026.07.10 MNIST 주석의 `744 = 28 * 28`은 잘못됐고 올바른 값은 784다.
- MNIST CSV 저장 filename과 graph 입력 filename이 서로 다른 code version이 있다.
- 2026.07.13 음식 거리 표 일부는 Euclidean distance가 아니라 거리 제곱값이다.
- 2026.07.13 Dropout은 test 때 rate를 1로 바꾸는 것이 아니라 inference에서 자동 비활성화된다.
- 2026.07.14 Word2Vec persistence block은 주석 처리되어 있다.
- 독립 `toji-word2vec.py`는 `dataOut/toji.wakati`를 저장한 뒤 경로 없는 `toji.wakati`를 읽어 판본 내부 경로가 일치하지 않는다. 2026.07.15 날짜 노트의 후속 판본은 `dataOut + 'toji.tokens'`를 직접 읽는다.
- 2026.07.15 날짜 Bayesian filter는 `pass`가 남은 초안이지만, 현재 독립 `bayes_test.py`와 2026.07.16 날짜 기록은 완성 판본이다.
- 2026.07.20 소득 회귀의 “10세트는 따로 빼둠” 주석은 실제 `test_size=0.3` 코드와 일치하지 않는다.
- 2026.07.20 OCR은 풀이·결과가 없는 과제 상태다.
- 2026.07.21 선호도 KNN은 전체 data로 min/max를 계산한 뒤 split하여 preprocessing leakage가 있다.
- 2026.07.21 5-fold 그림과 실제 10-fold code를 구분해야 한다.
- 2026.07.21 날짜 sonar code와 독립 `sonarTestKFold.py`는 읽는 dataset이 다르다.
- 2026.07.22 첨부 heatmap·tree는 날짜 Decision Tree code보다 독립 교육 source 판본과 더 잘 대응하며, 두 판본은 feature 범위·tree 최대 깊이·저장 절차가 다르다.

날짜별 원본·첨부·교육자료는 수정하지 않고, 대상 총정리에서 정확한 구분을 함께 기록한다.


#### \# Machine Learning 수업을 다시 연결하기
Machine Learning 수업의 핵심은 algorithm 이름을 외우는 것이 아니라 같은 문제 해결 흐름을 반복하는 것이다.

문제 정의 -\> data 수집 -\> feature와 label 결정 -\> data 탐색 -\> leakage 없는 전처리 -\> train/validation/test 또는 cross validation -\> model 선택 -\> fit -\> predict -\> metric 평가 -\> 오류 분석 -\> artifact와 재현성 확인

회귀·SVM·KNN·Decision Tree·Naive Bayes·신경망은 서로 다른 model이지만, 올바른 data 분리와 평가가 필요하다는 점은 같다.

Text는 token과 vector로, image는 pixel tensor로, 표 데이터는 feature matrix로 바뀌지만 결국 model이 계산할 수 있는 숫자 입력으로 만드는 과정이다.

좋은 metric 하나만으로 model이 실무에서 유용하다고 단정할 수 없다. data가 대표성을 가지는지, leakage가 없는지, FP와 FN의 비용이 무엇인지, 결과가 실제 artifact로 남았는지, 같은 환경에서 재현 가능한지를 함께 확인해야 한다.
