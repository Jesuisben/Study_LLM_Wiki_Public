# Technical coverage library

기술 범위는 **합집합 Coverage floor를 먼저 유지하고**, 회사와 직무에 따라 S+/S/A/B의 깊이와 학습시간을 조정한다. 회사에서 중요도가 낮다는 이유만으로 Academy 질문·실제 이력서·프로젝트 방어에 필요한 기술을 삭제하지 않는다.

## Zero-Prerequisite teaching contract

교재는 사용자가 개발 개념을 거의 모른다는 전제에서 시작한다. 프로젝트에서 사용했다는 이유로 이론을 이미 안다고 가정하지 않는다.

처음 등장하는 핵심 용어는 최소 다음을 제공한다.

1. **full English name** — 약자라면 풀네임
2. **한글 뜻**
3. plain-language definition — 쉬운 정의
4. **왜** 존재하는지 / 어떤 문제를 해결하는지
5. 필요한 **선행** 개념 — 학습자가 모를 수 있으면 한 단계 내려가 설명
6. 어떻게 동작하는지 — 초보자가 따라갈 수 있는 수준
7. 비슷하거나 헷갈리는 개념과 차이 — 필요할 때
8. 실제 프로젝트 연결 — 근거가 있을 때만 별도

다음 용어는 사용 흔적만 보고 이미 안다고 가정하지 않는다.

- Bean
- DI = Dependency Injection = 의존성 주입
- HTTP Header
- JWT = JSON Web Token
- JVM = Java Virtual Machine
- JPA = Java Persistence API
- IoC = Inversion of Control
- REST = Representational State Transfer
- CI/CD = Continuous Integration / Continuous Delivery 또는 Deployment

예를 들어 DI를 설명할 때 바로 `Bean을 주입한다`라고 끝내지 않는다. 먼저 `의존성(Dependency)`이 무엇인지, `주입(Injection)`이 무엇인지, 객체가 필요한 객체를 직접 생성하는 방식과 무엇이 다른지 설명한 뒤 Spring에서 생성자 주입 등으로 어떻게 지원하는지 연결한다.


## Self-Contained Study contract

The textbook must be a **Self-Contained Study** resource for the concepts it chooses to teach. As relevant, each important technical topic teaches:

1. official English term;
2. Korean meaning;
3. Korean pronunciation;
4. easy definition;
5. **why it exists** / problem solved;
6. **prerequisite** concepts;
7. **how it works**;
8. internal flow when interview-relevant;
9. **confusing alternatives** / differences;
10. common misconceptions;
11. current vs legacy context;
12. project connection only when evidenced;
13. how much to say in the interview.

A learner should not need an outside source to understand a prerequisite that the final spoken answer itself depends on. If an important term appears in `면접에서 이렇게 답하기` but the same card or earlier textbook section does not teach the concept needed to understand that term, **prerequisite closure fails**. External links may be supplemental, not required for core comprehension.

## Universal Web Developer Core

- Java/OOP/JVM: abstraction, encapsulation, inheritance, polymorphism, interface/abstract class, overload/override, equals/hashCode, exceptions, collections, generics, immutability, stack/heap, GC/JIT
- Web/HTTP/Servlet: request/response, method, status, header, cookie/session, CORS, servlet/filter/interceptor, REST, stateless
- Spring: Bean, DI/IoC, stereotype, controller/service/repository, AOP basics, validation, exception handling, transaction, Security Filter Chain, Authentication/Authorization/SecurityContext
- JPA/DB: entity, persistence context, dirty checking, lazy/eager, cascade, orphanRemoval, transaction, join, index, normalization, isolation/lock, N+1
- Frontend: JavaScript/TypeScript, component/props/state, hook, useEffect, event/rendering, React Router, async/Promise, axios/fetch, browser storage
- SQL: DDL/DML/DQL, PK/FK, group/having, joins, subquery, aggregate, null
- Infrastructure/Deployment: Linux process/service/port, Docker image/container/network/volume, CI/CD, DNS, HTTPS/TLS, load balancer, AWS basics, Terraform basics
- Testing/Engineering: unit/integration/E2E, mocking basics, logging, exception/debugging, Git branch/merge/rebase/PR, code review

## Academy Required Pool

Academy raw questions/prompts를 빠짐없이 inventory한다. Universal Core에 없는 legacy topic이 있더라도 질문 자체를 삭제하지 않는다. 예를 들어 Servlet/JSP, older Java behavior, legacy interview fact가 있으면:

1. 원문 질문을 보존하고
2. 현재 공식 개념과 legacy context를 분리해 설명하고
3. 면접에서 안전한 답을 만든다.

Academy가 강조한 범위는 실제 회사에서 낮은 우선순위라도 Coverage에서 제거하지 않는다.

## 회사별 Deepening

회사별 S+/S/A/B는 다음을 조절한다.

- 설명 깊이
- 꼬리질문 수
- project mapping depth
- mock interview 빈도
- interview-eve review priority

회사별 Priority Map이 **Coverage floor를 낮추지는 않는다**.
