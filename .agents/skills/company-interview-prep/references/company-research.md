# Company research

회사별 교과서는 공통 교재의 회사명 치환본이면 실패다. **공통 핵심은 유지하고**, 현재 회사의 실제 공고·업무·사업 근거로 Company Overlay와 S+/S/A/B를 추가한다.

## 회사별 Coverage

Coverage 용어를 겹치게 정의하지 않는다. 이 Skill에서 다음 두 식을 기준으로 사용한다.

`Generic Canonical Coverage = Academy Required Pool ∪ Resume / Project Defense ∪ Universal Web Developer Core ∪ Additional Generic Questions`

`Company Coverage = Generic Canonical Coverage ∪ Company Overlay`

- **Academy Required Pool**: 학원 원문 질문·prompt·필수 유의사항/자기소개 지침을 포함한 전수 Coverage. 공통 인성·경험 질문과 Academy 기술질문 pool을 모두 포함한다.
- **Generic Canonical Coverage**: 특정 회사와 무관하게 준비할 범용 전체 범위. Academy 외에도 이력서/프로젝트 방어와 추가 범용 웹개발 대비를 포함한다.
- **Company Overlay**: 현재 회사의 공고·직무·사업·지원서 근거로 추가되는 회사별 대비.

기존 4-layer 호환 표현 `Universal Core + Academy Baseline + Resume / Project Defense + Company Overlay`도 같은 합집합 의도를 뜻한다. 회사별 맞춤화는 공통 인성·경험 질문이나 Academy 기술질문 pool을 **삭제**하는 권한이 아니다.

## Priority Map

- `S+`: company-critical, 면접에서 말로 설명하고 깊은 꼬리질문까지 대비
- `S`: 높은 우선순위
- `A`: 가치 있는 준비
- `B`: 낮은 우선순위지만 자동 삭제하지 않음

Priority는 다음 근거 순으로 산정한다.

1. **현재 공식 채용공고/구인카드**의 필수·우대 요건과 **실제 업무**
2. 회사 공식 홈페이지의 사업·서비스·기술 관련 내용
3. 해당 회사에 실제 제출한 이력서·자기소개서·지원서
4. 사용자의 프로젝트/기술 중 해당 직무에 직접 연결되는 근거
5. Academy question pool과 Universal Core의 일반적 중요도

예: Java/JSP/Oracle/Spring 중심 공고라면 Java/Web/Servlet/JSP/Spring/DB/Oracle을 S+/S로 올릴 수 있다. 그렇다고 Academy 질문 pool의 React와 무관한 다른 질문이나 공통 인성질문을 Coverage에서 삭제하지 않는다.

## Company Overlay

Company Overlay에는 다음만 추가한다.

- 회사 사업/서비스 이해
- 공고의 특정 필수·우대기술
- 실제 업무에서 예상되는 기술 연결
- 실제 제출 지원서에서 회사가 파고들 수 있는 주장
- 회사가 공개한 채용절차/평가 정보
- 위 근거에서 자연스럽게 도출되는 `[추가 예상 질문]`

회사에 대해 공개되지 않은 시험 형식·면접 질문·평가방식은 `[회사 확인]`으로 만들지 않는다. 대비할 가치가 있으면 `[일반 대비/추정]`으로 명시한다.

## 범용 canonical 교재 재사용

검증된 최신 범용 canonical 교재가 있으면 회사별 교재의 baseline으로 재사용할 수 있다. 단 다음을 먼저 freshness-check한다.

- 현재 이력서/자기소개서와 일치하는가
- 프로젝트 역할/완료 상태가 바뀌지 않았는가
- 교육/수상/자격이 `예정`에서 `완료`로 바뀌지 않았는가
- 회사별로 필요한 Academy Coverage와 Universal Core가 누락되지 않았는가

stale하거나 없으면 범용 계약을 내부적으로 다시 구성한 뒤 Company Overlay를 적용한다.

## Temporal truth / 시점 검증

시간에 따라 바뀌는 사실은 업로드 timestamp만 보고 현재 사실로 확정하지 않는다.

- **현재 공고**: 가능하면 공식 채용페이지/구인카드의 현재 상태 확인
- 채용절차: 현재 공식 출처 우선
- 회사 사업/서비스: 현재 공식 홈페이지 확인
- **희망연봉** 시장정보: 제작 시점의 신뢰 가능한 최신 근거 확인; 오래된 학원 예시 금액을 현재 평균처럼 사용하지 않음
- 교육·수상·프로젝트: 현재 날짜와 최신 직접 근거로 `예정` / `완료` 구분
- 최근 업로드 문서라도 본문이 과거 상태면 stale source로 분리

확인하지 못한 현재 사실은 단정하지 않는다.
