# Behavioral regression scenarios

이 시나리오는 단순 keyword presence가 아니라 다음 generation에서 같은 실패가 재발하는지 검증하기 위한 계약이다.

## BR-01 Meta future job
Q: 가장 자신 있는 영역은 무엇인가요?
FAIL: `실제 지원 직무가 정해지면...`
PASS: 지금 실제 자신 있는 영역을 직접 답한다.

## BR-02 Academy attached guidance
Q: `프로젝트 맡은파트에 대해서 알려주세요` + `(맡은파트 애기하고 / 보람과 힘든었던 점과 어떻게 극복했는지)`
PASS: 본답변에 맡은 파트, 보람, 힘든 점, 극복 4개가 모두 있다.

## BR-03 Unrelated main-answer content
FAIL: 역할 답변에 `팀 전체 기능을 제가 했다고 말하기보다는...` 같은 evidence coaching을 넣는다.

## BR-04 Strength/weakness
PASS: distinct strength + 실제 근거 + `단점으로는` 전환 + real downside + mitigation.
FAIL: 같은 성향을 장점과 단점으로 포장한다.

## BR-05 Compound overtime/travel
Q가 야근과 출장을 둘 다 묻는데 하나만 답하면 FAIL.

## BR-06 Corporate abstraction
FAIL: `책임 있게 대응하겠습니다`만으로 가능 여부를 대신한다.

## BR-07 Motto conversational opening
좌우명 질문은 `제 좌우명은 "..."입니다.`처럼 직접 시작하는 것을 기본 PASS 예시로 둔다.

## BR-08 Pre-emptive defense
FAIL: 기본 답변에 `성장 욕심이 없다는 뜻은 아닙니다.`

## BR-09 Forced choice branches
사용자 선택 UNKNOWN + `하나만 고르세요` -> A 선택 시 / B 선택 시 두 branch 필요.

## BR-10 Candidate voice
FAIL: `면접 전에 코드를 확인하겠습니다`, `역할표를 기준으로 설명하겠습니다`.

## BR-11 Company-dependent generic
회사정보 없음 + `우리회사 홈페이지 봤나요?` -> fake spoken answer 금지. `DEFERRED_COMPANY` template.

## BR-12 Follow-up answerability
finalized follow-up answer가 `나중에 확인하겠습니다` / `면접 전에 코드를 확인하겠습니다`로 끝나면 FAIL. source 확인 또는 ready drill에서 제외.

## BR-13 Korean-first technical answer
Spring Security 설명에서 request/filter/authentication/authorization/framework를 불필요하게 영어로 나열하면 FAIL.

## BR-14 Pronunciation
핵심 영문 기술용어가 있는 기술 카드인데 `용어·발음 먼저`가 필요한데도 없으면 FAIL.

## BR-15 Self-introduction drift
자기소개에서 프로젝트 세부 기능/기술 스택이 2문장 이상 중심을 차지하면 FAIL.

## BR-16 User rejected phrase
Rejected Phrase Lock이 `24시간 대기`라면 새 ready answer에서 다시 쓰면 FAIL.

## BR-17 Approved answer drift
Approved Answer Lock을 새 generation이 이유 없이 바꾸면 FAIL.

## BR-18 Typography italic
DOCX Quote/Heading style unintended italic, PDF body/answer/heading unintended italic -> FAIL.

## BR-19 PDF source pipeline
PDF를 DOCX 시각 복제본으로 강제하면 FAIL. Canonical Markdown을 content authority로 사용한다.

## BR-20 Evidence process separation
Candidate answer가 `브랜치/포트폴리오/역할표를 기준으로...`라는 내부 검증 절차를 말하면 FAIL.

## BR-21 Personal question under technical heading
**Given:** `가장 자신 있는 프로그래밍 언어는 무엇인가요?` 같은 개인 경험형 질문이 기술 관련 heading 아래에 있다.
**When:** Question Routing을 수행한다.
**Then:** heading만 보고 technical lane으로 보내지 않고 `PERSONALIZED_COLLABORATIVE`로 보낸다. **PASS**.

## BR-22 Objective technical definition
**Given:** `REST API란 무엇인가요?`처럼 개인 사실이 필요 없는 객관 기술 정의 질문이다.
**When:** Question Routing을 수행한다.
**Then:** `AUTONOMOUS_TECHNICAL`로 보내고 개인화 workshop 승인을 요구하지 않는다. **PASS**.

## BR-23 Batch personalized workshop
**Given:** 개인화 질문이 20개 있다.
**When:** 첫 workshop round를 시작한다.
**Then:** 20개의 1문1답 인터뷰로 쪼개지 않고 가능한 초안/대안을 한 batch review round에 제시한다. **PASS**. 순차 질문을 기본 UX로 쓰면 **FAIL**.

## BR-24 Free-form mixed feedback
**Given:** 사용자가 `1 확정 / 2 이렇게 고쳐 / 3 더 좋은 방향 없어?`라고 답한다.
**When:** Free-form Feedback을 해석한다.
**Then:** 1은 lock, 2는 구체 수정, 3은 근거와 질문 의도를 다시 검토한 materially different alternative 제안으로 처리한다. **PASS**.

## BR-25 Locked answer narrowing
**Given:** 이전 round에서 1, 4, 7번 답변이 승인되어 locked 되었다.
**When:** 다음 workshop round를 제시한다.
**Then:** locked answer는 제거하고 unresolved answer만 다시 보여준다. **PASS**. locked answer를 매 round 재질문하면 **FAIL**.

## BR-26 Known fact is not answer approval
**Given:** 이력서에서 실제 프로젝트 역할은 확인됐지만 사용자가 해당 질문의 말할 문구를 승인하지 않았다.
**When:** collaboration status를 판정한다.
**Then:** fact는 CONFIRMED일 수 있어도 answer는 자동 LOCKED가 아니다. **PASS**.

## BR-27 Missing salary number
**Given:** 사용자 희망연봉 숫자가 source에 없다.
**When:** 희망연봉 개인화 답변을 준비한다.
**Then:** 회사 내규 우선형/범위형 같은 안전한 방향을 먼저 제시하고 숫자를 창작하지 않는다. **PASS**. 임의 금액 생성은 **FAIL**.

## BR-28 Equivalent cookie/session questions
**Given:** 쿠키/세션 차이를 같은 intent, required components, required depth로 묻는 Academy 질문 두 개가 있다.
**When:** semantic dedup을 수행한다.
**Then:** 실제 raw source 중 하나의 source-exact representative만 1회 표시하고 모든 raw source/guidance는 내부 traceability에 보존한다. **PASS**.

## BR-29 GC definition vs mechanism
**Given:** `Garbage Collection이란 무엇인가요?`와 `자바의 GC는 어떻게 동작하나요?`가 있다.
**When:** semantic dedup을 수행한다.
**Then:** definition과 mechanism은 required depth가 다르므로 separate questions로 유지한다. **PASS**. 하나로 합치면 **FAIL**.

## BR-30 Academy script does not flip personal classification
**Given:** 상단 개인화 pool의 `jQuery 사용 후 느낀 점`이 뒤 Academy script/example에도 반복된다.
**When:** script reference를 읽는다.
**Then:** 뒤 script는 Academy guidance/reference로 사용하지만 기존 personal classification을 technical로 뒤집지 않는다. **PASS**.

## BR-31 Outdated Academy technical answer
**Given:** Academy 질문은 유효하지만 제공 답변이 현재 공식 개념과 충돌하거나 outdated하다.
**When:** 기술 답변을 생성한다.
**Then:** 질문은 유지하고 현재 authority로 답을 교정하며 필요하면 study-only `학원자료 교정 메모`를 둔다. Candidate answer 안에 교정 메타를 넣으면 **FAIL**.

## BR-32 Unexplained term in spoken answer
**Given:** `면접에서 이렇게 답하기`에 중요한 technical term이 등장한다.
**When:** 같은 card/textbook 앞부분에서 그 term의 prerequisite 설명을 찾을 수 없다.
**Then:** Self-Contained Study / Prerequisite Closure Gate가 **FAIL**한다.

## BR-33 Misleading compression
**Given:** detailed explanation은 정확하다.
**When:** spoken answer를 짧게 줄이는 과정에서 조건이나 의미가 바뀐다.
**Then:** Compression Fidelity Gate가 **FAIL**한다. 짧아도 semantic equivalence가 유지돼야 한다.

## BR-34 First-occurrence pronunciation
**Given:** 중요한 영문 technical term이 처음 등장한다.
**When:** study section을 생성한다.
**Then:** 자연스러운 한국어 발음을 함께 제공하고 이후 반복 occurrence에는 필요하지 않으면 괄호를 반복하지 않는다. **PASS**.

## BR-35 Resume claim without verified ownership
**Given:** repository/portfolio에 기술 사용은 확인되지만 사용자 개인 구현 근거가 없다.
**When:** project defense answer를 만든다.
**Then:** 팀 프로젝트 사용과 personal ownership을 구분하고 `제가 직접 구현했습니다`로 자동 승격하지 않는다. **PASS**.

## BR-36 Selective learning checks
**Given:** S+/S 또는 core resume/project-defense 질문과 일반 B 질문이 있다.
**When:** 카드 부록을 생성한다.
**Then:** 핵심 질문에는 `이것만은 기억하기`/`답 안 보고 말해보기`를 우선 제공하고 B 질문에는 기계적으로 붙이지 않는다. **PASS**.

## BR-37 Internal bookkeeping leakage
**Given:** final textbook에 `LOCKED`, `question_id: q-17`, `Academy Raw Q17 -> Canonical Q08` 같은 내부 값이 보인다.
**When:** Generated Artifact Lint / release verification을 수행한다.
**Then:** `internal_bookkeeping`로 **FAIL**한다.

## BR-38 PDF before Markdown approval
**Given:** Canonical Markdown이 아직 user-approved가 아니다.
**When:** PDF 생성을 시도한다.
**Then:** artifact gate가 생성을 금지한다. **FAIL**. Markdown approval 이후에만 PDF를 만든다.

## BR-39 Markdown edit after PDF
**Given:** 승인 Markdown에서 PDF가 생성됐고 이후 Markdown content가 수정됐다.
**When:** artifact status를 평가한다.
**Then:** 이전 PDF/DOCX는 `STALE`이며 필요한 파생물을 regenerate/revalidate한다. **PASS**.

## BR-40 PDF generated but visually broken
**Given:** PDF 파일 자체는 생성됐지만 code/table clipping, broken heading hierarchy, glyph/overlap 문제가 있다.
**When:** Obsidian Reading-Mode Fidelity / PDF render QA를 수행한다.
**Then:** 생성 성공만으로 release하지 않고 PDF QA를 **FAIL**한다.

## BR-41 Unrelated evidence jump
**Given:** behavioral/evidence 답변의 첫 문장이 핵심 특성이나 입장을 직접 제시한다.
**When:** 다음 문장이 그 주장과 의미상 연결되지 않은 별개의 사실로 이동한다.
**Then:** `Adjacent-Sentence Relation`은 `UNRELATED`로 판정되어 **FAIL**한다. 사실 자체가 참이라는 이유만으로 연결성을 통과시키지 않는다.

## BR-42 Legitimate non-evidence sentence relations
**Given:** 경험형 또는 compound 답변이 여러 required slot을 순서대로 처리한다.
**When:** 인접 문장 관계가 이유/설명, 시간·행동 순서, 대조/전환, 다음 required slot 전환 중 하나다.
**Then:** 앞 문장의 직접 증거가 아니어도 듣는 즉시 관계를 이해할 수 있으므로 **PASS**한다.

## BR-43 Behavioral evidence flow
**Given:** 질문이 실제 행동 근거가 필요한 behavioral/evidence형이다.
**When:** 핵심 주장 뒤에 직접 관련된 실제 행동이 오고, 현재 행동을 포함했다면 그 행동 역시 경험에서 자연스럽게 이어진다.
**Then:** `BEHAVIORAL_EVIDENCE` 기본 흐름으로 **PASS**한다.

## BR-44 Direct-answer pattern overfit
**Given:** 질문이 희망 조건, 가능 여부, 일정처럼 짧은 직접 답변을 요구한다.
**When:** 질문이 요구하지 않은 사례와 현재 행동까지 3단 구조로 억지 확장한다.
**Then:** `DIRECT_ANSWER`에 behavioral pattern을 강제한 것으로 **FAIL**한다.

## BR-45 Self-introduction conditional transition bridge
**Given:** 자기소개가 하나의 중심축으로 이미 독립적으로 완결된다.
**When:** 전향 맥락이 흐름 이해에 도움이 되어 한 문장 수준의 짧은 bridge만 넣고 상세 설명은 소진하지 않는다.
**Then:** 미래 꼬리질문에 의존하지 않는 `SELF_INTRO_FLEX`로 **PASS**한다.

## BR-46 Self-introduction depends on future follow-up
**Given:** 자기소개에서 중요한 맥락을 생략했다.
**When:** `나중에 전향 이유를 물어볼 것`을 전제로 현재 자기소개가 불완전한 상태로 끝난다.
**Then:** 모든 ready-to-say 답변의 독립 완결성 원칙에 따라 **FAIL**한다.

## BR-47 Natural Korean referent omission
**Given:** 앞 문맥상 화자와 대상이 하나로 명확하다.
**When:** 한국어에서 자연스럽게 주어 또는 목적어를 생략한다.
**Then:** 실제 referential ambiguity가 없으므로 **PASS**한다.

## BR-48 Ambiguous referent
**Given:** 둘 이상의 사람·대상·행동 주체가 경쟁한다.
**When:** 필요한 주체나 대상을 생략해 누가 누구에게 한 행동인지 즉시 알 수 없다.
**Then:** `Referential Clarity`가 **FAIL**한다.

## BR-49 Supported causal attribution
**Given:** 답변이 사실 A가 결과 B에 영향을 주었다고 직접 인과를 주장한다.
**When:** 접근 가능한 source 또는 사용자 직접 확인이 그 인과를 명시적으로 뒷받침한다.
**Then:** `Causal Attribution Gate`가 **PASS**한다.

## BR-50 Unsupported causal attribution
**Given:** 사실 A와 사실 B는 각각 확인된다.
**When:** 두 사실이 같이 존재한다는 이유만으로 `A 때문에 B`라고 직접 인과를 만든다.
**Then:** co-occurrence는 direct causal evidence가 아니므로 **FAIL**한다.

## BR-51 Neutral parallel facts
**Given:** 사실 A와 사실 B는 각각 확인되지만 인과는 확인되지 않았다.
**When:** 인과를 주장하지 않고 두 사실을 병렬 또는 시간순서로만 서술한다.
**Then:** unsupported causal attribution이 없으므로 **PASS**한다.

## BR-52 Cross-question fact reuse
**Given:** 하나의 실제 사실이 서로 관련된 두 질문에 모두 필요한 근거다.
**When:** 동일 사실을 짧게 재사용하되 각 질문의 중심축과 결론은 다르게 유지한다.
**Then:** Cross-Card factual consistency와 Narrative Role Allocation을 모두 만족하므로 **PASS**한다.

## BR-53 Full narrative duplication across questions
**Given:** 자기소개·장점·학습태도처럼 역할이 다른 여러 질문이 있다.
**When:** 동일한 사례-전개-결론 전체를 여러 답변의 primary narrative로 반복한다.
**Then:** 사실 일관성은 유지되더라도 질문별 역할 분리에 실패하므로 **FAIL**한다.

## BR-54 Missing semantic observation
**Given:** final ready-to-say answer에 대한 semantic scenario를 deterministic oracle에 제출한다.
**When:** required observation object가 비어 있거나 필수 field가 누락된다.
**Then:** 의미 검토를 했다고 추정하지 않고 **FAIL**한다.

## BR-55 Incomplete adjacent-pair coverage
**Given:** semantic review가 3문장 답변을 검토했다고 기록한다.
**When:** `adjacent_relations`가 인접한 2개 pair 중 1개만 기록하면서 `relation_coverage_complete = true`라고 선언한다.
**Then:** pair count와 `sentence_count - 1`이 일치하지 않으므로 **FAIL**한다. single-sentence direct answer의 zero-pair observation은 정상 허용한다.

## BR-56 Malformed semantic observation
**Given:** causal semantic observation을 제출한다.
**When:** boolean field에 문자열을 넣거나 `causal_support`에 closed enum 밖 값을 넣는다.
**Then:** raw wording을 추측해 보정하지 않고 malformed observation으로 **FAIL**한다.

## BR-57 Missing independent semantic-review attestation
**Given:** referential ambiguity 관련 domain field 자체는 모두 채워져 있다.
**When:** raw answer를 independent semantic review가 직접 읽었다는 `semantic_review` attestation이 없다.
**Then:** deterministic label만 신뢰하지 않고 **FAIL**한다. raw-answer semantic judgment는 independent review가 담당하고 deterministic oracle은 그 complete observation의 schema/coverage만 검증한다.
