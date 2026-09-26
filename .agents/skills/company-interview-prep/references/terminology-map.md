# Terminology map

사용자가 프로젝트 파일명을 **공식 기술명**처럼 외우지 않도록 돕는다.

| 사용자에게 익숙한 이름 | 실제 분류 | 더 정확한 표현 | 공식/관례 여부 |
|---|---|---|---|
| `AppRoutes.tsx` | 프로젝트 고유 파일명 | React Router route configuration / route definitions를 모아 둔 파일 | 공식 파일명 아님 |
| `SecurityConfig.java` | 프로젝트/관례적 설정 클래스명 | Spring Security configuration class | 공식 파일명 아님 |
| `MemberService` | 프로젝트 서비스 클래스명 | member domain business/service layer class | 공식 클래스명 아님 |
| `Dockerfile` | 표준 파일명 | container image build recipe/instructions | 공식 |
| `.github/workflows/*.yml` | GitHub Actions convention | workflow definition | 공식 경로/기능 있음 |
| `main.tf` | Terraform configuration filename convention | root/module configuration file | 관례적 이름, 공식 언어는 HCL/Terraform configuration |
| `application.properties` | Spring Boot 설정 파일명 | externalized configuration | 공식 관례 |
| `application.yml` | Spring Boot 설정 파일명 | YAML externalized configuration | 공식 관례 |
| `Controller` | Spring MVC 계층 역할 | request handling / endpoint layer | 역할 개념 |
| `Repository` | data access abstraction | persistence/data access layer | 역할 개념 |

## 잘못 가르치기 쉬운 표현

- `AppRoutes.tsx는 Routing Table이다` → 너무 강한 표현. 파일 내용에 따라 route configuration/definitions를 모은 프로젝트 파일이라고 설명.
- `SecurityConfig.java가 Spring Security다` → 틀림. 설정 클래스이고 내부에 SecurityFilterChain 등이 있을 수 있음.
- `MemberService가 Spring 공식 클래스다` → 틀림. 개발자가 만든 서비스 클래스명.
- `Route = API endpoint` → frontend route와 backend endpoint를 분리.
- `JWT = 암호화` → JWT 자체는 token format이고 signature/encoding/optional encryption을 구분.
- `RS256 = 암호화 알고리즘` → 면접에서는 RSA 기반 digital signature algorithm이라고 설명.

## recursive terminology

전문용어를 설명하면서 새 전문용어가 나오면 그 자리에서 다시 푼다.

예:

`Persistence Context`를 설명할 때 `Entity`와 `Transaction`이 나온다면:

- Entity = DB table row와 연결되는 객체 모델
- Transaction = 여러 DB 작업을 하나의 논리 단위로 처리하는 방식

이 정도의 선행 설명 없이는 "영속성 컨텍스트는 Entity를 관리하는 1차 캐시"라고 끝내지 않는다.
