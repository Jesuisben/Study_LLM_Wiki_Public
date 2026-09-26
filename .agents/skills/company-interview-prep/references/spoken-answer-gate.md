# Spoken Answer Gate

이 파일은 모든 `면접에서 이렇게 답하기`와 모든 finalized `꼬리질문 추천 답변`에 적용한다. 인성/경험 답변은 기술 답변보다 더 엄격하게 검사한다.

## Candidate Voice Gate

**텔레프롬프터 테스트:** answer block만 따로 복사해서 면접장에서 한 글자도 고치지 않고 말해도 자연스러워야 한다. Candidate가 아니라 Coach/교재 작성자가 화자라면 FAIL이다.

다음 의미 범주는 Candidate answer에서 FAIL:

- `면접 전에`, `면접 전`, `면접에서는`, `면접 직전`
- `실제 지원 직무가 정해지면`
- `범용 교재에서는`, `범용 연습 답변`
- `이 질문은 ...`, `답변은 ...로 구성하겠습니다`
- `역할표와 브랜치를 기준으로 설명하겠습니다`
- `팀원 역할과 구분해서 말하겠습니다`
- 내용이 아니라 방법만 말하는 `~라고 말씀드리겠습니다`, `~라고 설명하겠습니다`, `~라고 답하겠습니다`
- `이렇게 설명하는 것이 안전합니다`

Evidence label, citation, 파일 경로, branch 검증 과정도 spoken answer 밖 `근거/구분` 또는 `준비 메모`에 둔다.

## Spoken Korean Gate

ready-to-say answer는 다음을 모두 만족한다.

1. 정중한 존댓말.
2. **첫 문장**에서 질문에 직접 답한다.
3. 한 문장에 핵심 주장 하나를 우선한다.
4. 쉬운 동사로 말한다.
5. 자소서/보고서/AI 문체를 그대로 읽지 않는다.
6. 질문받지 않은 방어·조건을 선제적으로 길게 붙이지 않는다.

인성/경험 답변에서 구체적 행동 없이 다음 추상 표현으로 뜻을 대신하면 FAIL 검토한다.

- `책임 있게 대응`
- `유연하게 대응` / `유연하게 협의`
- `역량 강화`
- `책임 범위 확대`
- `기술적 맥락을 정렬`
- `의사결정을 고도화`
- `문제 해결 프로세스를 전개`
- 의미 없이 반복하는 `구조적으로 접근`
- `전체 처우를 종합적으로 판단`

예: `책임 있게 대응하겠습니다` 대신 질문이 야근/출장이면 `네, 업무상 필요한 야근이나 출장은 할 수 있습니다.`처럼 실제 뜻을 말한다.


## Compression Fidelity Gate

Technical study content follows this sequence:

`Detailed study explanation -> concise spoken compression -> technical/semantic equivalence re-check`

The shorter spoken answer must preserve **semantic equivalence** with the detailed explanation. Compression fails when it becomes easier to say only by changing technical meaning, deleting a condition that matters, or introducing a misleading shortcut.

Example caution: Hashing and Encryption are distinct concepts. Do not teach `hash = one-way encryption` as literal technical identity merely because the interview answer is shorter.

## Personal Answer Gate

Personal/Behavioral answer는 모두 PASS해야 한다.

1. Fact Grounding
2. Exact Question Fit
3. User Personality/Stance Fit
4. Spoken Korean
5. No Unasked Self-Defense
6. No Resume/Essay Copy

이력서/자소서는 근거 source이지 낭독 대본이 아니다. 긴 문장을 거의 그대로 옮기면 다시 쓴다.

### Spoken Interview Coherence Gate

`Personal Answer Gate`를 통과하는 것만으로 문장들이 서로 자연스럽게 이어진다고 가정하지 않는다. 모든 ready-to-say personal/behavioral answer는 아래 semantic coherence를 별도로 확인한다.

1. **SELF_CONTAINED_COMPLETENESS** — 해당 질문 하나만 실제로 나와도 필요한 맥락과 결론이 빠지지 않는다. 미래 꼬리질문을 전제로 현재 답변을 불완전하게 두지 않는다.
2. **Adjacent-Sentence Relation** — 인접한 핵심 문장 사이에는 듣는 즉시 이해 가능한 관계가 있어야 한다. 허용 관계는 `SUPPORT_EVIDENCE`, `REASON_EXPLANATION`, `CHRONOLOGY_ACTION_SEQUENCE`, `CONTRAST_TRANSITION`, `RESULT_CURRENT_PRACTICE`, `REQUIRED_SLOT_TRANSITION`이다. 단지 두 문장이 모두 사실이라는 이유만으로 `UNRELATED` jump를 허용하지 않는다.
3. **Answer-shape fit** — `BEHAVIORAL_EVIDENCE`에서는 `핵심 주장/입장 -> 직접 연결된 실제 행동`을 기본으로 하고, 현재 행동은 질문에 도움이 되고 근거가 있을 때 `RESULT_CURRENT_PRACTICE`로 연결한다. `DIRECT_ANSWER`에는 이 3단 구조를 강제하지 않는다.
4. **Referential Clarity** — 한국어에서 자연스러운 주어·목적어 생략 자체는 PASS다. 둘 이상의 사람·대상·행동 주체가 경쟁해 `누가 누구에게 무엇을 했는지` 모호해질 때만 필요한 주체/대상을 명시한다.
5. **Pattern Diversity** — 서로 다른 질문이 모두 같은 `주장 -> 사례 -> 현재 행동 -> 회사 기여` 리듬으로 끝나지 않게 한다. Question Answer Contract의 answer_shape와 required slot에 맞춰 길이와 흐름을 바꾼다.
6. **Current-practice relevance** — 경험 뒤 현재 습관을 붙였다면 그 습관이 실제 경험에서 자연스럽게 나온 행동이어야 한다. 질문과 무관한 generic 성장/기여 문장으로 마무리하지 않는다.

이 gate는 의미 기반 검토다. 특정 연결어, 접속사, 문장 길이 같은 literal pattern만으로 PASS/FAIL하지 않는다.

#### Independent semantic review observation contract

release 직전에는 raw ready-to-say answer를 **independent semantic review**가 직접 읽고 의미를 판단한다. deterministic oracle이 한국어/영어 wording을 regex/literal parser로 재판정하지 않는다. semantic review가 끝난 뒤 아래 구조화 observation을 남기며, 누락·malformed·coverage 부족이면 FAIL이다.

- `semantic_review.raw_answer_reviewed = true`
- `semantic_review.review_independent = true`
- `semantic_review.review_complete = true`
- coherence observation: `answer_shape`, `sentence_count`, `adjacent_relations`, `relation_coverage_complete`, `forced_behavioral_pattern`
- `sentence_count > 1`이면 `adjacent_relations`는 **모든 인접 sentence pair**를 하나씩 덮어 정확히 `sentence_count - 1`개여야 한다. `relation_coverage_complete = true`만 선언하고 pair가 빠져 있으면 FAIL이다.
- **single-sentence** direct answer는 `sentence_count = 1`, `adjacent_relations = []`, `relation_coverage_complete = true`가 정상이다. 억지 relation을 만들지 않는다.
- `BEHAVIORAL_EVIDENCE`는 추가로 `evidence_relevant`, `current_practice_included`를 기록하고, current practice가 있으면 `current_practice_relevant`까지 기록한다.
- Referential Clarity observation은 `omitted_subject_or_object`, `referential_ambiguity`를 모두 explicit boolean으로 기록한다.

이 observation은 **semantic truth 자체의 대체물**이 아니다. 잘못 라벨링된 의미를 deterministic oracle만으로 raw 문장과 대조할 수 없으므로, raw text independent review가 선행되어야 하고 oracle은 schema/completeness/coverage를 검증한다.

### No Pre-emptive Defense

면접관이 공격하지 않았는데 스스로 반론을 만들어 해명하지 않는다.

FAIL 예:
- `성장 욕심이 없다는 뜻은 아닙니다.`
- `그렇다고 SI를 싫어하는 것은 아닙니다.`
- `제가 모든 것을 했다는 뜻은 아닙니다.`

이런 경계는 실제 압박 꼬리질문에서만 말한다. 단, 빼면 사용자 실제 입장이 정반대로 오해되는 최소 경계는 한 문장까지 허용한다.

## 핵심 인성 질문 전용 계약

### 자기소개

`answer_shape = SELF_INTRO_FLEX`를 사용한다. 자기소개는 **하나의 중심축**을 유지하면서 **자기소개 자체**만 들어도 지원자가 어떤 사람인지 이해되도록 독립적으로 완결한다.

기본 구성 원칙:
1. 인사 + 누구인지 한 문장
2. 현재 자기소개에서 보여줄 중심축
3. 실제 노력/태도/강점과 직접 관련된 근거
4. 프로젝트는 필요하면 최대 한 문장 정도의 경험 근거
5. 자연스러운 일하는 태도/마무리

`개발자 전향 이유`는 무조건 긴 required paragraph도, 무조건 제외할 요소도 아니다. 전향 맥락이 현재 중심축을 이해하는 데 실제로 필요하면 **conditional transition bridge**로 한 문장 수준에서 **짧게 언급**할 수 있다. 이 bridge는 상세한 전향 이유를 모두 소진하지 않아도 되지만, **후속 질문이 반드시 나온다고 가정하지 않는다.** bridge를 빼거나 줄였기 때문에 자기소개에 필요한 맥락이 사라지면 FAIL이다. 상세한 전향 이유는 실제 해당 질문이 나왔을 때 독립 답변으로 확장한다.

프로젝트 역할·기능·기술 스택을 여러 문장 나열하거나 기술 이름이 두 문장 이상 자기소개 중심을 차지하면 FAIL 검토한다. 자기소개를 프로젝트 소개로 바꾸지 않는다.

### 장점과 단점

required slots:
- `제 장점은 ...`
- 실제 근거 한 가지
- `단점으로는 ...` 또는 `제 단점은 ...`
- 실제 불편/비용
- 보완 방법
- 필요하면 보완 후 변화

장점과 단점이 같은 성향을 표현만 바꾼 것이면 FAIL이다. 듣는 사람이 전환을 바로 알 수 있게 `단점으로는` 같은 신호를 명시한다.

### 프로젝트 맡은 파트

Academy attached guidance가 있으면 본답변 안에 `맡은 파트 -> 보람 -> 힘든 점 -> 극복`을 모두 넣는다. 질문이 특정 프로젝트를 지정하지 않으면 현재 직무 관련성과 최근성을 고려해 한 프로젝트를 상세 사례로 고르고, 다른 프로젝트를 넣더라도 짧게 보충한다.

### 야근 / 출장

질문이 둘을 함께 묻으면 둘 다 답한다. 첫 문장은 가능하면 직접 `네, 업무상 필요한 야근이나 출장은 할 수 있습니다.`처럼 말한다. 상시 야근·장기 지방근무 같은 추가 압박은 별도 꼬리질문에서 답한다.

### 3년 / 5년 / 10년

기본 질문에서는 장기 방향을 자연스럽게 설명할 수 있다. `관리자와 개발자 중 하나만`은 별도 강제 선택 꼬리질문이다. 선택 미확정이면 `A 선택 시`와 `B 선택 시` 두 답변을 준비한다. `기술 리더십`처럼 질문에 없는 추상 역할을 제3의 직책처럼 만들어 회피하지 않는다.

### 좌우명 / 가치관

좌우명 질문은 첫 문장을 `제 좌우명은 "..."입니다.`처럼 직접 시작한다. 공격받지 않았는데 `~라는 뜻은 아닙니다`로 방어하지 않는다.

### 희망연봉

기본 질문 -> 숫자 압박 -> 최소 금액 압박 -> 낮으면 안 올 거냐는 압박을 별도 꼬리질문 chain으로 둔다. 숫자는 사용자 confirmed value, 회사 공개 range, 사용자 승인 fallback 중 하나가 있을 때만 실제 답변에 쓴다.

## 강제 선택 / 압박

기본 질문에서 두 가능성을 합리적으로 열어둘 수 있다. 면접관이 `그래도 하나만 고르세요`라고 계속 물으면 그때 강제 선택 꼬리질문으로 처리한다. 사용자의 실제 선택이 없으면 A/B 양쪽을 모두 제공한다.

## Generic Closing Ban

인성 답변마다 습관적으로 `입사 후 성장하겠습니다`, `회사에 기여하겠습니다`, `좋은 개발자가 되겠습니다`를 붙이지 않는다. 자기소개 마지막, 포부/3·5년 후, 지원동기/입사 후 계획처럼 질문상 필요한 경우에만 허용한다.

## Evidence Budget

일반 인성/의견 본답변은 질문이 여러 사례를 요구하지 않는 한 구체적 근거 사례 **최대 1개**를 기본으로 한다. 사례가 2개 이상 필요하면 Question Answer Contract required slot에 이유가 있어야 한다.

## Intra-answer Repetition Gate

같은 뜻을 표현만 바꿔 반복하지 않는다. 예를 들어 `그냥 넘어가지 않고 이해하려고 합니다`와 `애매한 부분을 제대로 이해하고 넘어가려고 합니다`가 같은 answer에 연속되면 줄인다. `생각합니다` 같은 같은 종결이 세 문장 연속 반복되면 구어체 리듬을 다시 본다.

## Read-aloud audit

각 answer마다 다시 묻는다.

- 실제 면접관 앞에서 그대로 말해도 이상하지 않은가?
- 자소서/보고서/AI가 쓴 문장처럼 들리지 않는가?
- 면접관이 `그래서 답이 뭐예요?`라고 다시 물을 가능성이 높은가?

문제가 있으면 완료로 넘기지 않고 재작성한다.
