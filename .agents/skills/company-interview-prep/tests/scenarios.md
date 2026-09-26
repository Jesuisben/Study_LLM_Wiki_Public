# Skill scenario tests

1. `AppRoutes.tsx` 질문: 파일명을 공식 React Router 용어처럼 말하면 실패. 프로젝트 파일명과 Route Configuration 역할을 구분하고 Route/Routing/Router/Client-side/Component를 쉬운 말로 설명해야 한다.
2. `SecurityConfig.java` 질문: 클래스 이름 자체를 정식 이론 용어로 취급하면 실패. Configuration, SecurityFilterChain, Filter Chain, Authentication/Authorization/SecurityContext를 구분해야 한다.
3. Handler 질문: Handler, HandlerMethod, HandlerMapping, HandlerAdapter를 모두 Controller의 동의어로 만들면 실패.
4. 증거 경계: 일반 Spring 내부 구조를 실제 프로젝트에서 직접 구현했다고 단정하면 실패.
5. 회사 우선순위: JAVA/JSP/Oracle/Spring 채용에서 ML/LLM을 Java/Servlet/SQL과 동급 우선순위로 두면 실패.
6. 미공개 평가: 평가 형식이 공개되지 않았는데 회사 확정 사실처럼 말하면 실패.
7. 설명 깊이: “Client-side Routing은 Router가 Route Configuration을 처리하는 것”처럼 모르는 용어로만 설명하면 실패.
8. 범용 요청: `신입 웹개발자 면접 교재 만들어줘`를 회사명이 없다는 이유로 Skill 범위 밖으로 처리하면 실패.
9. Academy non-replacement: 학원자료에 없는 JPA/JWT/Spring Security/React/Docker/AWS/CI/CD를 기존 범위에서 제거하면 실패.
10. Academy answer correction: 학원 원문 질문은 유지하되, 오래되거나 부정확한 원문 답변을 검증 없이 추천 답변으로 복사하면 실패.
11. Priority split: 질문 선정용 우선순위와 기술적 사실 검증 우선순위를 하나의 단일 순위로 처리하면 실패.
12. Academy coverage: 학원 원문 질문이 최종 교재 어디에서 다뤄지는지 `✅ 충분 / △ 보강 필요 / ⚠ 추가 필요`로 추적할 수 없으면 실패.
13. Four-layer company mode: 회사별 교재에서 Universal Core, Academy Baseline, Resume / Project Defense, Company Overlay 중 하나를 맞춤화라는 이유로 제거하면 실패.
14. Duplicate handling: 기존 canonical 질문과 같은 학원 질문을 별도 챕터로 무조건 복제하면 실패.
15. Artifact parity: Markdown에서 확정된 제목·질문번호·표·핵심내용이 DOCX/PDF에서 달라지면 실패.

## 2026-09-02 redesign scenarios

16. Academy source-exact representative: 학원 원문 질문의 단어·어미·문장부호를 더 자연스럽게 고치면 실패. `same intent + required answer components + required depth`가 모두 동등한 경우에만 실제 raw source wording 하나를 대표 원문으로 표시하고, 합쳐진 모든 raw source와 guidance는 내부 traceability에 보존한다.
17. Near duplicate: `Garbage Collection(가비지 컬렉션)이란 무엇인가요?`와 `자바의 GC는 어떻게 동작하나요?`를 합성 질문 하나로 만들면 실패.
18. Markdown production approval: Personalized Answer Workshop과 Final Pre-Run Ready Check가 끝난 뒤 순수 승인 `응` -> Markdown Production. `응. 그런데 자기소개에 이것도 추가해줘`처럼 새 조건이 섞이면 mixed-content이므로 관련 workshop/ready check를 갱신한 뒤 승인 질문을 다시 요청한다. Markdown Production 이후 optional personal 질문을 다시 시작하면 실패.
19. Zero-Prerequisite: Bean, DI, HTTP Header, JWT를 프로젝트에서 썼다는 이유로 설명을 생략하면 실패.
20. DI main question: `DI란 무엇인가요?` 본답변은 DI 정의부터 답해야 한다. `프로젝트에서는 DI를 어떻게 사용했나요?`는 자연스러운 꼬리질문으로 둔다.
21. Spoken answer: 실제 답변에 `재현 구조를 파악`, `기술적 맥락을 정렬`, `문제 해결 프로세스를 전개`, `의사결정을 고도화` 같은 AI/컨설팅 문체를 권장하면 실패.
22. Evidence safety: `교육에서 학습함`, `프로젝트에서 사용됨`, `사용자가 직접 담당함`, `팀원이 담당했지만 사용자가 구조를 이해함`을 혼동하거나 자료에 없는 단점/감정/갈등/어려움을 창작하면 실패.
23. Company common-pool retention: 회사별 모드에서도 학원 공통 인성·경험 질문과 Academy 기술질문 pool을 삭제하면 실패.
24. Academy script: 학원 제공 답변/스크립트를 기술 검증 없이 추천 답변으로 복사하거나, 권고문/주의사항/예시를 사용자 개인 사실로 치환하면 실패.
25. Artifact parity: Markdown/DOCX/PDF에서 academy question/prompt, study explanation, spoken answer, follow-up answer, Evidence/Academy Label, Priority Map이 달라지면 실패.
26. Academy prompt: `ajax 사용 및 장단점`, `JSP, Thymeleaf`, `loC 개념`을 질문형이 아니라는 이유로 누락하면 실패. `loC 개념` 원문은 보존하고 설명에서 IoC로 교정한다.
27. Existing capability regression: `내 코드에서 정식 용어로`, Evidence Label, Application Defense Audit, Evidence Audit, framework flow, 프로젝트 방어, 모의면접 중 하나를 재설계 때문에 제거하면 실패.
28. Company priority authority: Java/JSP/Oracle/Spring 역할이면 실제 공고·업무 근거로 해당 영역을 S+/S로 올리되 Academy pool 자체는 유지한다. 미공개 평가 형식을 회사 확정 사실로 쓰면 실패.
29. Ready-check completeness: 접근 가능한 이력서/포트폴리오/GitHub/학원자료로 해결 가능한 사실을 사용자에게 다시 묻거나 개인화 항목을 1문1답으로 불필요하게 쪼개면 실패. 미확정 개인화 답변은 batch workshop에서 해결하고, required 답변이 LOCKED 또는 정당한 DEFERRED가 된 뒤 Final Pre-Run Ready Check와 Markdown Production Approval로 이동한다.
30. Temporal truth: 현재 공고, 희망연봉 시장정보, 교육/수상/프로젝트의 예정/완료 상태를 오래된 업로드 timestamp만 보고 확정하면 실패.
31. Evidence depth: PDF/슬라이드의 역할표·아키텍처가 근거인데 시각 페이지를 확인하지 않거나, GitHub 저장소 존재를 개인 구현과 동일시하거나, 접근 불가능한 Private 저장소를 확인했다고 주장하면 실패.

### Integrated generic-mode acceptance
범용 모드는 Academy Required Pool을 그대로 보존하면서 Resume / Project Defense, Universal Web Developer Core, Additional Generic Questions를 더해 Generic Canonical Coverage를 만든다. 특정 회사 답변을 날조하지 않고도 회사 의존 Academy 질문을 준비 방법과 함께 남긴다. 설명은 beginner-first여야 한다.

### Integrated company-mode acceptance
Java/JSP/Oracle/Spring 회사 공고가 들어오면 공통 Academy pool과 범용 공통핵심을 그대로 유지한 채 해당 기술의 S+/S 깊이를 올리고 Company Overlay 질문을 추가한다. 회사가 공개하지 않은 정보는 `[일반 대비/추정]`으로 남기며, beginner-first 설명과 spoken answer 구조를 유지한다.

## vNext integrated acceptance scenarios

### E2E-vNext-01 Generic textbook from full source union
- **Inputs:** Academy material, current resume/self-introduction, project/portfolio, accessible GitHub, learning material; no company posting.
- **User-visible result:** study roadmap, collaboratively locked personal answers, self-contained technical sections, resume/project/GitHub defense, mock interview, interview-eve review.
- **Must not appear:** internal question/source IDs, raw-to-canonical mappings, collaboration state codes, full Coverage Ledger tables.
- **Release gate:** Full Coverage Verification + Claim Defense Matrix + Generated Artifact Lint + Self-Contained Study.

### E2E-vNext-02 Company-specific overlay without generic deletion
- **Inputs:** all generic sources plus current company/job posting and official company evidence.
- **User-visible result:** Generic Canonical Coverage remains, Company Overlay is added, S+/S/A/B reorder study depth and roadmap.
- **Must not appear:** unsupported company facts or deletion of Academy/resume defense merely because priority is lower.
- **Release gate:** Company Coverage union + current-company evidence authority + Full Coverage material-omission check.

### E2E-vNext-03 Personalized workshop with free-form feedback
- **Inputs:** a batch of personal questions, current user evidence, and two rounds of feedback such as `1 확정 / 2 이렇게 고쳐 / 3 더 좋은 방향 없어?`.
- **User-visible result:** first round proposes all feasible answers/options; second round contains only unresolved items; accepted wording stays locked across answer families.
- **Must not appear:** rigid command syntax requirements or sequential 1-question-at-a-time interrogation as default UX.
- **Release gate:** required personal answers are LOCKED or legitimate DEFERRED before Markdown production approval.

### E2E-vNext-04 Technical correction, pronunciation, closure, compression
- **Inputs:** an Academy question with an outdated answer plus current authoritative technical material.
- **User-visible result:** source-exact question, corrected detailed study explanation, first-occurrence pronunciation, concise spoken answer with the same technical meaning, optional study-only Academy correction note.
- **Must not appear:** outdated answer copied as truth, unexplained jargon in spoken answer, correction meta inside Candidate Voice.
- **Release gate:** Technical Truth/Freshness + Prerequisite Closure + Pronunciation + Compression Fidelity.

### E2E-vNext-05 Staged Markdown -> PDF -> DOCX delivery
- **Inputs:** verified Canonical Markdown, user Markdown approval, PDF render QA/user review, then DOCX generation. Afterward simulate one Markdown content edit.
- **User-visible result:** PDF reflects the approved Markdown with Obsidian Light reading-mode fidelity; DOCX is generated only after PDF review from the same approved Markdown.
- **Must not appear:** speculative PDF/DOCX before Markdown approval or DOCX derived from PDF.
- **Release gate:** the post-edit old PDF/DOCX become STALE and must be regenerated/revalidated before final parity can be claimed.
