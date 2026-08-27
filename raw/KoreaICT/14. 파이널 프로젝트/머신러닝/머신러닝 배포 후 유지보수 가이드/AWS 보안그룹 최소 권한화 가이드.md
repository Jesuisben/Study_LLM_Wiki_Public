# 전세역전 운영 전 AWS Security Group 최소 권한화 상세 가이드

> 기준: `머신러닝 가이드 최종본(3).md`의 **68. 운영 전 AWS Security Group 최소 권한화** 확장판  
> 대상 구조: 전세역전 파이널 프로젝트의 메인 EC2 + ML EC2 + ALB + Passwordless EC2  
> 목적: 개발 중 편의를 위해 넓게 열어 둔 인바운드 규칙을 운영 직전에 **필요한 통신만 남기도록 한 단계씩 줄이는 것**
>
> **중요:** 이 문서는 한 번에 규칙을 전부 지우는 문서가 아님.  
> 반드시 **한 규칙 수정 → 바로 테스트 → PASS 확인 → 다음 규칙 수정** 순서로 진행함.

---

# 0. 이 작업에서 가장 중요한 원칙

Security Group 최소 권한화의 목적은 단순히 포트를 많이 닫는 것이 아님.

```text
정말 필요한 통신
→ 유지

서버 ↔ 서버 통신
→ 상대 서버의 Security Group으로 제한

관리자만 필요한 통신
→ 관리자 현재 공인 IP/32로 제한

같은 EC2 내부 통신
→ 외부 inbound가 필요 없는 경우 제거

인터넷 사용자가 직접 접근해야 하는 입구
→ 필요한 경우에만 0.0.0.0/0 유지
```

`0.0.0.0/0`의 의미:

```text
모든 IPv4 주소에서 접근 허용
```

이므로 운영 직전에는 반드시 다음 질문을 함.

```text
"이 포트를 인터넷의 아무 컴퓨터에서나 직접 호출할 이유가 있는가?"
```

대답이 **아니오**라면 `0.0.0.0/0`을 그대로 둘 이유가 없음.

---

# 1. 현재 전세역전 AWS 통신 구조

현재 프로젝트의 핵심 구조:

```text
인터넷 사용자
      │
      ▼
HOME-ALB
  80 / 443
      │
      ▼
메인 EC2
  ├─ Nginx / React
  ├─ Spring Boot
  └─ MySQL
      │
      │ Private IP :8000
      ▼
ML EC2
  └─ Docker / FastAPI
```

Passwordless는 별도 서버를 사용하는 구조이므로:

```text
Spring
   │
   └─ Passwordless REST 호출

사용자/관리자
   │
   └─ Passwordless에서 실제 필요한 공개 포트
```

가 별도로 존재함.

---

# 2. 이 프로젝트의 최종 목표 상태

## 2-1. 핵심 목표 표

| 대상 Security Group |    포트 | 최종 권장 Source                                | 목적                                       |
| ----------------- | ----: | ------------------------------------------- | ---------------------------------------- |
| `HOME-ALB-SG`     |    80 | `0.0.0.0/0` (적용)                            | HTTP 접속 및 HTTPS Redirect                 |
| `HOME-ALB-SG`     |   443 | `0.0.0.0/0` (적용)                            | 사용자의 HTTPS 접속                            |
| 메인 EC2 SG         |    80 | `HOME-ALB-SG` (적용)                          | ALB를 거친 요청만 Nginx로 전달                    |
| 메인 EC2 SG         |   443 | 보통 제거 (적용)                                  | HTTPS를 ALB에서 종료하는 현재 구조라면 EC2 직접 443 불필요 |
| 메인 EC2 SG         |  9022 | 외부 공개 제거 (적용)                               | Spring은 같은 EC2의 Nginx에서 접근               |
| 메인 EC2 SG         |  3306 | 외부 공개 제거 (적용)                               | MySQL을 인터넷에 직접 공개하지 않음                   |
| `ML-SG`           |  8000 | **메인 EC2 SG** (적용)                          | Spring → FastAPI Private IP 통신           |
| `ML-SG`           |    22 | 현재 CD 정책에 따라 별도 결정 (미적용)                    | GitHub Actions / 관리                      |
| `PASSWORDLESS-SG` | 11040 | 실제 Spring 호출 경로 확인 후 최소화 (미적용)              | Spring → Passwordless REST               |
| `PASSWORDLESS-SG` |  8143 | 관리자 공인 IP/32 권장 (미적용)                       | 관리자 페이지                                  |
| `PASSWORDLESS-SG` |  8080 | 실제 외부 사용 여부 확인 후 최소화 (미적용)                  | Auth 관련                                  |
| `PASSWORDLESS-SG` |  8443 | 실제 외부 사용 여부 확인 후 최소화 (미적용)                  | HTTPS/Auth 관련                            |
| `PASSWORDLESS-SG` | 12010 | 실제 클라이언트 흐름 확인 후 결정 (미적용)                   | User Connection                          |
| `PASSWORDLESS-SG` | 15010 | 실제 클라이언트 흐름 확인 후 결정 (미적용)                   | Push/WebSocket                           |
| 각 EC2 SG          |    22 | 현재 GitHub-hosted Actions 사용 여부에 따라 결정 (미적용) | SSH                                      |

---

# 3. 절대 먼저 하지 말아야 할 것

다음 행동은 금지.

```text
❌ 모든 0.0.0.0/0 규칙을 한 번에 삭제
❌ 메인 EC2의 80/443/9022/3306을 동시에 변경
❌ Passwordless 포트를 역할 확인 없이 한꺼번에 삭제
❌ SSH 22를 내 IP/32로 바꾼 뒤 GitHub Actions CD 확인 없이 종료
❌ 보안그룹 이름만 보고 수정하고 실제 연결된 EC2를 확인하지 않음
❌ 규칙 수정 전 현재 상태를 기록하지 않음
```

Security Group 변경은 즉시 적용될 수 있으므로,
잘못 바꾸면 서비스가 바로 끊길 수 있음.

---

# 4. 작업 전에 현재 상태 백업

AWS 콘솔에서 다음 화면을 열어둠.

```text
AWS Console
→ EC2
→ Network & Security
→ Security Groups
```

한국어 화면이면 대략:

```text
EC2
→ 네트워크 및 보안
→ 보안 그룹
```

---

## 4-1. 다음 SG를 찾음

최소:

```text
HOME-ALB-SG
메인 EC2에 연결된 Security Group
ML EC2에 연결된 Security Group
PASSWORDLESS-SG
```

이름이 다르면 실제 프로젝트에서 사용하는 이름을 기준으로 함.

---

## 4-2. 이름만 보지 말고 SG ID 기록

예:

```text
HOME-ALB-SG        sg-0123456789abcdef0
MAIN-EC2-SG        sg-11111111111111111
ML-SG              sg-22222222222222222
PASSWORDLESS-SG    sg-33333333333333333
```

AWS에서는 이름보다:

```text
sg-xxxxxxxxxxxxxxxxx
```

가 정확한 식별자임.

---

## 4-3. 각 EC2가 어떤 SG를 사용하는지 확인

AWS:

```text
EC2
→ Instances
→ 메인 EC2 선택
→ Security 탭
→ Security groups
```

기록:

```text
메인 EC2
Private IPv4:
Public IPv4 / Elastic IP:
연결 SG:
```

ML EC2도 동일하게 기록.

```text
ML EC2
Private IPv4:
Public IPv4 / Elastic IP:
연결 SG:
```

Passwordless EC2도 동일.

---

## 4-4. 현재 인바운드 규칙 캡처

각 Security Group:

```text
Security Group 선택
→ Inbound rules
```

현재 규칙을 스크린샷으로 저장하거나 메모함.

최소 다음을 기록:

```text
Type
Protocol
Port range
Source
Description
```

예:

```text
MAIN-EC2-SG

SSH        TCP 22    0.0.0.0/0
HTTP       TCP 80    0.0.0.0/0
Custom     TCP 9022  0.0.0.0/0
MYSQL      TCP 3306  0.0.0.0/0
```

문제가 생겼을 때 이 상태로 되돌릴 수 있어야 함.

---

# 5. AWS Security Group 규칙 수정 기본 방법

Security Group 선택 후:

```text
Inbound rules
→ Edit inbound rules
```

한국어면:

```text
인바운드 규칙
→ 인바운드 규칙 편집
```

---

## 5-1. 기존 규칙 삭제

삭제할 규칙 오른쪽:

```text
Delete
```

또는:

```text
삭제
```

를 누름.

아직 `Save rules`를 누르기 전이면 적용되지 않음.

---

## 5-2. Security Group을 Source로 지정하는 방법

예를 들어:

```text
ML-SG 8000
Source = 메인 EC2 SG
```

로 만들 때:

```text
Type        Custom TCP
Port        8000
Source      Custom
```

Source 입력란에서:

```text
MAIN-EC2-SG
```

또는:

```text
sg-xxxxxxxx
```

검색.

AWS가 실제 Security Group 항목을 보여주면 그것을 선택함.

**직접 글자만 입력하고 끝내지 말고 AWS 검색 결과의 SG 항목을 선택해야 함.**

---

## 5-3. 관리자 IP/32 의미

예를 들어 현재 내 공인 IP가:

```text
YOUR_ADMIN_PUBLIC_IP
```

이면:

```text
YOUR_ADMIN_PUBLIC_IP/32
```

로 사용.

`/32`는:

```text
그 IP 한 개만 허용
```

이라는 뜻.

AWS Source에서:

```text
My IP
```

를 선택하면 현재 접속 중인 공인 IP를 자동으로 넣어주는 경우가 있음.

단, 학원/집/모바일 핫스팟처럼 네트워크를 바꾸면 공인 IP도 바뀔 수 있음.

---

# 6. 실제 최소 권한화 진행 순서

이 문서에서는 반드시 다음 순서로 진행함.

```text
1. ML-SG 8000
2. 메인 EC2 3306
3. 메인 EC2 9022
4. 메인 EC2 80
5. 메인 EC2 443 확인
6. Passwordless
7. SSH 22
8. Outbound 점검
9. Public IP / Elastic IP 점검
```

매 단계마다 테스트함.

---

# 7. 1단계 — ML-SG 8000 최소 권한화

## 7-1. 목표

변경 전 예:

```text
ML-SG
Custom TCP
8000
0.0.0.0/0
```

변경 후:

```text
ML-SG
Custom TCP
8000
MAIN-EC2-SG
```

즉:

```text
인터넷 사용자 ───── X ─────→ ML EC2 :8000

메인 EC2
Spring ───────────────────→ ML EC2 Private IP :8000 ✅
```

---

## 7-2. 왜 가능한가

Spring은 운영에서:

```text
ML_BASE_URL=http://<ML_EC2_PRIVATE_IP>:8000
```

형태로 ML EC2를 호출함.

따라서 인터넷 전체에서 FastAPI 8000에 접근할 이유가 없음.

---

## 7-3. AWS에서 실제 수정

```text
AWS Console
→ EC2
→ Security Groups
→ ML-SG 선택
→ Inbound rules
→ Edit inbound rules
```

기존:

```text
Custom TCP | 8000 | 0.0.0.0/0
```

삭제.

새 규칙:

```text
Type        Custom TCP
Protocol    TCP
Port        8000
Source      Custom
Source 값   메인 EC2 Security Group
Description Spring EC2 -> FastAPI
```

예:

```text
TCP 8000
Source = sg-11111111111111111 (MAIN-EC2-SG)
```

`Save rules`.

---

## 7-4. 수정 직후 첫 번째 테스트

메인 EC2에 MobaXterm으로 접속.

실행:

```bash
curl http://<ML_EC2_PRIVATE_IP>:8000/health
```

정상:

```json
{"status":"ok"}
```

### PASS

```text
메인 EC2 → ML EC2 Private IP:8000 정상
```

---

## 7-5. 두 번째 테스트 — 실제 Spring AI 호출

브라우저:

```text
https://example.com
```

중개인 로그인 후 매물 등록에서 AI 시세예측 실행.

확인:

```text
SALE
JEONSE
MONTHLY
```

중 최소 하나는 실제 호출.

PASS:

```text
AI 예상 가격 정상 출력
```

가능하면 `/admin/models`도 확인.

```text
https://example.com/admin/models
```

관리자 ML 상태 조회 정상.

---

## 7-6. 실패하면

방금 만든 8000 규칙만 확인.

가장 먼저 확인:

```text
1. Source로 메인 EC2 SG를 정확히 선택했는지
2. 메인 EC2와 ML EC2가 같은 VPC인지
3. ML EC2 Private IP가 맞는지
4. ML 컨테이너가 실행 중인지
```

ML EC2:

```bash
sudo docker ps
curl http://127.0.0.1:8000/health
```

ML 내부에서는 정상인데 메인 EC2에서 실패한다면 SG/네트워크 문제 가능성이 큼.

필요하면 **방금 삭제한 기존 8000 규칙만 임시 원복**:

```text
8000
0.0.0.0/0
```

후 원인을 찾음.

다른 규칙까지 동시에 만지지 않음.

---

# 8. 2단계 — 메인 EC2 MySQL 3306 공개 제거

## 8-1. 목표

변경 전 예:

```text
MYSQL/Aurora
TCP 3306
0.0.0.0/0
```

변경 후:

```text
3306 인터넷 공개 없음
```

---

## 8-2. 왜 제거 가능한가

현재 구조:

```text
메인 EC2
├─ Spring
└─ MySQL
```

Spring과 MySQL이 같은 EC2에서 동작함.

현재 Docker도 host network 구조를 사용하므로 Spring이 MySQL에 접근하기 위해
인터넷에서 3306을 받을 필요가 없음.

---

## 8-3. AWS에서 삭제

```text
EC2
→ Security Groups
→ MAIN-EC2-SG
→ Inbound rules
→ Edit inbound rules
```

찾기:

```text
TCP 3306
Source 0.0.0.0/0
```

삭제 후 저장.

---

## 8-4. 수정 직후 서비스 테스트

브라우저에서:

```text
로그인
매물 목록
매물 상세
관심매물
추천 페이지
관리자 화면
```

등 DB 조회가 필요한 기능을 확인.

PASS:

```text
로그인 정상
DB 조회 정상
매물 조회 정상
```

---

## 8-5. Spring 로그 확인

메인 EC2:

```bash
sudo docker logs --tail 100 <BACK_DOCKER_CONTAINER>
```

다음 오류가 없어야 함.

```text
Communications link failure
Connection refused
HikariPool connection error
Could not connect to MySQL
```

---

# 9. 3306을 닫은 뒤 MySQL Workbench는 어떻게 사용하는가

운영 DB를 확인할 일이 있어도:

```text
3306 → 0.0.0.0/0
```

을 다시 상시 개방하지 않음.

권장 순서:

```text
1순위 SSH Tunnel
2순위 내 현재 공인 IP/32만 임시 허용
```

---

# 10. Workbench 권장 방식 — Standard TCP/IP over SSH

MySQL Workbench에서 새 Connection 생성.

Connection Method:

```text
Standard TCP/IP over SSH
```

입력 예:

```text
SSH Hostname:
<메인 EC2 Public IP 또는 Elastic IP>:22

SSH Username:
ubuntu

SSH Key File:
기존 EC2 private key 파일

MySQL Hostname:
127.0.0.1

MySQL Server Port:
3306

Username:
<DB_USERNAME>

Password:
<DB_PASSWORD>
```

`Test Connection`.

이 방식에서는:

```text
내 PC
  │
  │ SSH 22
  ▼
메인 EC2
  │
  │ localhost:3306
  ▼
MySQL
```

이므로 외부 3306 공개가 필요 없음.

---

## 10-1. 주의

SSH 22가 내 IP에서 접근 가능한 상태여야 함.

GitHub Actions 때문에 22를 넓게 열어둔 경우에도 Workbench는 SSH Tunnel 사용 가능.

---

# 11. 차선책 — Workbench 때문에 3306 직접 열어야 할 경우

권장하지 않지만 정말 필요하다면:

```text
TCP 3306
Source = 현재 내 공인 IP/32
```

만 임시 추가.

예:

```text
3306
YOUR_ADMIN_PUBLIC_IP/32
```

작업 종료 후 **즉시 해당 규칙 삭제**.

절대 다시:

```text
3306
0.0.0.0/0
```

으로 두지 않음.

---

# 12. 3단계 — 메인 EC2 9022 공개 제거

## 12-1. 목표

변경 전:

```text
TCP 9022
0.0.0.0/0
```

변경 후:

```text
외부 9022 규칙 삭제
```

---

## 12-2. 왜 가능한가

현재 외부 사용자의 정상 흐름:

```text
사용자
↓
ALB
↓
Nginx
↓
Spring
```

Spring이 같은 메인 EC2 내부에 있으므로 인터넷 사용자가:

```text
메인 EC2 Public IP:9022
```

로 Spring을 직접 호출할 필요가 없음.

---

## 12-3. AWS 수정

```text
MAIN-EC2-SG
→ Inbound rules
→ Edit inbound rules
```

삭제:

```text
Custom TCP
9022
0.0.0.0/0
```

저장.

---

## 12-4. 테스트

브라우저:

```text
https://example.com
```

테스트:

```text
로그인
매물 목록
매물 상세
추천
관리자 화면
```

Chrome DevTools:

```text
F12
→ Network
```

API 요청이 정상적으로:

```text
200
201
204
```

등 의도된 응답을 반환하는지 확인.

---

## 12-5. PASS 의미

```text
ALB/Nginx를 통한 Spring 접근은 정상
Spring 9022 직접 공개는 불필요
```

---

## 12-6. 실패하면

9022 규칙을 원복하기 전에 먼저:

```text
Nginx 설정
Spring 컨테이너 상태
Spring listening port
```

확인.

메인 EC2:

```bash
sudo docker ps
```

Spring 로그:

```bash
sudo docker logs --tail 100 <BACK_DOCKER_CONTAINER>
```

문제가 정말 SG 변경으로 발생했다면 **9022 규칙만 임시 원복**.

---

# 13. 4단계 — 메인 EC2 80을 HOME-ALB-SG로 제한

## 13-1. 이 단계가 의미하는 것

변경 전:

```text
인터넷
↓
메인 EC2 Public IP:80 직접 접근 가능
```

변경 후:

```text
인터넷
↓
HOME-ALB
↓
메인 EC2:80
```

만 허용.

즉 사용자는 반드시 ALB를 거쳐야 함.

---

## 13-2. 먼저 ALB SG 확인

```text
EC2
→ Load Balancers
→ HOME-ALB 선택
→ Security
```

ALB가 사용하는 SG 확인.

예:

```text
HOME-ALB-SG
sg-aaaaaaaaaaaaaaaaa
```

---

## 13-3. ALB Listener 확인

```text
EC2
→ Load Balancers
→ HOME-ALB
→ Listeners and rules
```

보통 현재 구조:

```text
80  → HTTPS 443 Redirect
443 → Target Group
```

또는:

```text
80 → Target Group
443 → Target Group
```

실제 현재 설정을 확인.

---

## 13-4. Target Group 포트 확인

```text
EC2
→ Target Groups
→ 메인 서비스 Target Group
```

확인:

```text
Target port = 80
Health check port/path
```

현재 ALB가 메인 EC2의 80으로 전달하는 구조인지 확인한 뒤 SG 수정.

---

## 13-5. MAIN-EC2-SG 수정

기존:

```text
HTTP
TCP 80
0.0.0.0/0
```

삭제.

새 규칙:

```text
Type      HTTP
Protocol  TCP
Port      80
Source    HOME-ALB-SG
```

예:

```text
80
Source = sg-aaaaaaaaaaaaaaaaa
```

Description:

```text
ALB -> Nginx
```

저장.

---

# 14. 메인 EC2 80 변경 직후 테스트

## 14-1. 도메인 테스트

브라우저:

```text
https://example.com
```

PASS:

```text
메인 페이지 정상
정적 파일 정상
API 정상
```

---

## 14-2. 주요 기능 테스트

최소:

```text
로그인
매물 목록
매물 상세
추천
관리자
```

확인.

---

## 14-3. ALB Target Health 확인

```text
EC2
→ Target Groups
→ Targets
```

메인 EC2 Target:

```text
Healthy
```

인지 확인.

Unhealthy가 되면:

```text
Target port
Health check path
MAIN-EC2-SG 80 Source
HOME-ALB-SG
```

를 확인.

---

# 15. 메인 EC2 Public IP 직접 접속 테스트

보안 강화 후에는 정상적으로:

```text
http://<메인 EC2 Public IP>
```

직접 접근이 막히거나 응답되지 않을 수 있음.

그 대신:

```text
https://example.com
```

는 정상이어야 함.

이 상태가 목표.

```text
Public IP 직접 우회 ❌
ALB 도메인 경유 ✅
```

---

# 16. 5단계 — 메인 EC2 443 규칙 확인

현재 HTTPS가:

```text
사용자
↓ HTTPS 443
ALB
↓ HTTP 80
메인 EC2
```

구조라면 메인 EC2 Security Group에:

```text
443
0.0.0.0/0
```

을 둘 필요가 없음.

---

## 16-1. 삭제 전 확인

다음 세 가지를 먼저 확인.

```text
1. ALB Listener 443 존재
2. ACM 인증서가 ALB에 연결
3. Target Group이 메인 EC2 80으로 전달
```

셋 다 맞으면 메인 EC2 직접 443은 보통 제거 가능.

---

## 16-2. 443 삭제 후 테스트

```text
https://example.com
```

전체 기능 정상인지 확인.

ALB의:

```text
HOME-ALB-SG 443 → 0.0.0.0/0
```

은 사용자 HTTPS 접속을 위해 유지.

즉:

```text
ALB 443 공개 ✅
메인 EC2 443 직접 공개 ❌
```

가 목표.

---

# 17. 6단계 — Passwordless Security Group 최소화

Passwordless는 다른 포트보다 조심해서 진행함.

가이드 기준 역할:

```text
8143   관리자 페이지
8080   Auth 서버
8443   HTTPS/Auth 관련
11040  REST 호출 (Spring → Passwordless)
12010  User Connection
15010  Push/WebSocket
```

**이 포트들을 모른 채 한 번에 닫으면 안 됨.**

---

# 18. Passwordless 11040 — 먼저 실제 Spring 호출 주소 확인

현재 Spring 배포 환경에는:

```text
PASSWORDLESS_AUTH_SERVER_URL
```

환경변수가 전달됨.

메인 EC2에서 Spring 컨테이너 이름을 확인:

```bash
sudo docker ps
```

환경변수 확인 예:

```bash
sudo docker inspect <BACK_DOCKER_CONTAINER> \
  --format '{{range .Config.Env}}{{println .}}{{end}}' \
  | grep PASSWORDLESS_AUTH_SERVER_URL
```

결과 예:

```text
PASSWORDLESS_AUTH_SERVER_URL=http://10.x.x.x:11040
```

또는:

```text
PASSWORDLESS_AUTH_SERVER_URL=http://<Public-IP>:11040
```

---

## 18-1. Private IP를 사용 중이면

가장 좋은 구조:

```text
PASSWORDLESS-SG
TCP 11040
Source = MAIN-EC2-SG
```

즉:

```text
Spring EC2 → Passwordless Private IP:11040 ✅
인터넷 → Passwordless:11040 ❌
```

---

## 18-2. Public IP를 사용 중이면

바로 MAIN-EC2-SG Source로 바꾸기 전에 구조를 확인해야 함.

Security Group 참조는 보통 VPC 내부 통신 구조에서 쓰므로,
Spring이 Passwordless의 **Private IP로 호출하도록 바꾸는 것이 가능한지** 먼저 검토.

현재 프로젝트를 막판에 크게 변경하지 않을 계획이라면:

```text
현재 호출 경로 유지
→ 실제 필요한 Source만 최소화 가능한지 확인
```

하고, 모르겠다면 11040을 무작정 닫지 않음.

---

# 19. Passwordless 8143 관리자 페이지

관리자만 사용하는 포트라면:

```text
8143
0.0.0.0/0
```

대신:

```text
8143
<관리자 현재 공인 IP>/32
```

권장.

AWS에서:

```text
PASSWORDLESS-SG
→ Edit inbound rules
```

기존 8143 전체 공개 삭제.

새 규칙:

```text
Custom TCP
8143
My IP
```

또는 현재 공인 IP `/32`.

---

## 19-1. 테스트

관리자 PC 브라우저에서 Passwordless 관리자 페이지 접속.

PASS:

```text
관리자 PC에서는 접속 가능
다른 네트워크에서는 차단되는 것이 정상
```

---

# 20. Passwordless 8080 / 8443 / 12010 / 15010

이 포트는 **현재 Passwordless 클라이언트가 실제 어디에서 접속하는지 확인한 후 결정**.

다음과 같이 분류.

### 서버 내부에서만 필요

```text
→ MAIN-EC2-SG
또는 실제 호출 서버의 SG
```

### 관리자만 필요

```text
→ 관리자 공인 IP/32
```

### 일반 사용자 브라우저/클라이언트가 인터넷에서 직접 접근해야 함

```text
→ 서비스 구조상 공개가 필요할 수 있음
```

따라서 이 네 포트를:

```text
"모르니까 전부 삭제"
```

하지 않음.

---

# 21. Passwordless 규칙 변경 순서

한 포트씩 진행.

```text
1. 8143 관리자 IP/32
   → 관리자 페이지 테스트

2. 11040 Spring 호출 경로 확인
   → Private IP면 MAIN-EC2-SG 제한
   → 패스워드리스 로그인 테스트

3. 8080 확인
   → 패스워드리스 로그인 테스트

4. 8443 확인
   → 패스워드리스 로그인 테스트

5. 12010 확인
   → 실제 사용자 인증 테스트

6. 15010 확인
   → 실제 인증/연결 테스트
```

각 단계 PASS 후 다음으로 넘어감.

---

# 22. Passwordless 테스트

일반 USER 계정으로 실제 Passwordless 인증 전체 과정을 수행.

체크:

```text
등록
인증 요청
인증 완료
로그인 완료
Spring 응답 정상
```

Spring 로그:

```bash
sudo docker logs --tail 200 <BACK_DOCKER_CONTAINER>
```

다음 오류가 없는지 확인:

```text
Connection refused
Connect timeout
Read timeout
Passwordless server unreachable
```

---

# 23. 7단계 — SSH 22는 가장 마지막에 결정

SSH 22는 다른 포트와 다르게 현재 CI/CD 구조 때문에 특별함.

현재 Python/Spring CD는 GitHub Actions의:

```text
appleboy/ssh-action
```

으로 EC2에 SSH하여 배포하는 방식임.

---

# 24. 수동 관리만 생각하면 가장 안전한 기본값

일반적으로 수동 SSH만 필요하면:

```text
TCP 22
Source = 내 현재 공인 IP/32
```

가 좋음.

예:

```text
22
YOUR_ADMIN_PUBLIC_IP/32
```

그러면 내 네트워크에서만 SSH 가능.

---

# 25. 그런데 현재 프로젝트에서는 바로 그렇게 하면 안 되는 이유

GitHub-hosted Actions Runner는 매 실행마다:

```text
내 PC 공인 IP
```

에서 접속하는 것이 아님.

GitHub의 Runner가 자체 공인 IP로 EC2에 SSH함.

따라서 EC2 SSH 22를:

```text
내 IP/32
```

만 남기면:

```text
내 MobaXterm SSH ✅
GitHub Actions CD ❌
```

가 될 수 있음.

---

# 26. 현재 파이널 프로젝트에서 현실적인 SSH 정책

현재 구조를 그대로 유지하면서 발표/마감까지 CI/CD를 유지해야 한다면:

```text
22번 포트는 CI/CD를 위한 예외로 관리
RSA/private key 인증 유지
Password 로그인 비활성 권장
```

이라는 점을 명확히 알고 있어야 함.

즉 68장의 다른 핵심 포트를 먼저 최소화:

```text
3306 전체 공개 제거
9022 전체 공개 제거
8000 메인 EC2 SG만
80 ALB-SG만
Passwordless 가능한 범위 최소화
```

한 뒤 SSH는 별도 예외로 남길 수 있음.

---

# 27. SSH까지 완전히 제한하려면

향후 다음 중 하나로 배포 방식을 바꿈.

```text
self-hosted GitHub Actions Runner
고정 Public IP를 가진 Runner
VPN/Bastion/SSM 기반 배포
Private deployment 경로
```

그 후:

```text
22 → 관리자 IP/32
또는
22 → 고정 Runner IP/32
```

로 제한.

---

# 28. SSH 규칙을 바꿀 경우 반드시 CD 테스트

SSH Source를 변경했다면 GitHub에 안전한 작은 변경을 반영해 실제 CD가 실행되는지 확인.

확인:

```text
GitHub
→ Actions
→ Spring CD
→ 성공 여부

GitHub
→ Actions
→ Python ML CD
→ 성공 여부
```

실패 로그에:

```text
i/o timeout
connection timed out
dial tcp
ssh: connect
```

등이 보이면 22번 Source 문제 가능성이 큼.

---

# 29. SSH 잠금 사고 방지

22번 규칙을 삭제/제한하기 전:

```text
현재 MobaXterm SSH 세션을 끄지 말고 유지
```

하는 것이 좋음.

잘못 바꿨더라도 기존 세션이 살아 있다면 상태 확인이 쉬움.

단 Security Group 변경이 기존 연결에 미치는 영향은 상황에 따라 다를 수 있으므로,
**기존 세션이 항상 무조건 유지된다고 가정하지 않음.**

---

# 30. Outbound Rules는 어떻게 할 것인가

Security Group에는:

```text
Inbound
Outbound
```

가 있음.

이 문서의 핵심 작업은 **Inbound 최소 권한화**임.

현재 프로젝트에서 Outbound까지 막판에 과도하게 제한하면:

```text
Docker Hub pull
GitHub/API 호출
Kakao API
메일 서버
OAuth
Passwordless
Spring → ML
외부 공공 API
```

등이 예상치 못하게 실패할 수 있음.

따라서 현재 파이널 프로젝트의 마지막 보안 정리에서는:

```text
Inbound 우선 최소화
Outbound는 명확한 통신 목록을 확정하기 전 무리하게 제한하지 않음
```

을 권장.

---

# 31. Security Group은 방화벽이지만 상태 기반임

AWS Security Group은 stateful 특성이 있으므로,
허용된 inbound 요청에 대한 응답 트래픽을 위해 반대 방향 인바운드 규칙을 별도로 만들 필요는 없음.

예:

```text
MAIN-EC2-SG
→ ML-SG:8000 요청 허용
```

이면 FastAPI의 응답을 위해:

```text
ML-SG → MAIN-EC2-SG 임의 포트 inbound
```

같은 규칙을 따로 만들 필요 없음.

---

# 32. 사용하지 않는 Public IP / Elastic IP 점검

최소 권한화가 끝난 뒤 AWS:

```text
EC2
→ Elastic IP addresses
```

확인.

사용하지 않는 Elastic IP가 있으면:

```text
Associate 상태
연결 EC2
실제 필요성
```

확인.

불필요한 EIP는 비용이 발생할 수도 있으므로 사용하지 않는 주소는 정리 후보.

---

# 33. ML EC2 Public IP는 왜 존재할 수 있는가

런타임 Spring → FastAPI 통신은:

```text
Private IP
```

를 사용함.

하지만 현재 GitHub Actions CD가:

```text
Public IP / Elastic IP
→ SSH 22
```

로 접속한다면 ML EC2에 Public 주소가 필요할 수 있음.

즉:

```text
FastAPI 서비스 통신용 Public IP ❌
CD SSH 접속용 Public IP ✅ 가능
```

로 구분함.

---

# 34. 메인 EC2 Public IP도 같은 원칙

사용자 서비스 진입은:

```text
example.com
→ ALB
→ EC2
```

이고 메인 EC2 Public IP 직접 접근은 막아도 됨.

하지만 현재 Spring CD가 Public IP SSH를 사용한다면:

```text
EC2 Public IP
```

가 배포 경로에는 계속 필요할 수 있음.

---

# 35. 단계별 테스트표

| 단계 | 변경 | 바로 해야 하는 테스트 | PASS |
|---|---|---|---|
| 1 | ML 8000 → MAIN-EC2-SG | Main EC2 `curl ML_PRIVATE_IP:8000/health` + AI 예측 | 둘 다 성공 |
| 2 | Main 3306 전체 공개 제거 | 로그인/매물/추천/DB 기능 | DB 오류 없음 |
| 3 | Main 9022 전체 공개 제거 | example.com API 전체 | 정상 |
| 4 | Main 80 → HOME-ALB-SG | 도메인 접속 + Target Health | 정상/Healthy |
| 5 | Main 443 제거 여부 | HTTPS 사이트 전체 | 정상 |
| 6 | Passwordless 포트 단계 제한 | Passwordless 실제 로그인 | 정상 |
| 7 | SSH 22 정책 변경 | MobaXterm + GitHub CD | 필요한 두 경로 정상 |

---

# 36. 문제 발생 시 원복 원칙

예:

```text
8000 변경
→ 서비스 실패
```

했으면:

```text
8000만 원복
```

함.

다음처럼 하면 안 됨.

```text
8000 문제 발생
→ 3306도 열기
→ 9022도 열기
→ 80도 0.0.0.0/0
```

그러면 어떤 규칙이 원인인지 알 수 없음.

---

# 37. 원복 방법

Security Group:

```text
EC2
→ Security Groups
→ 해당 SG
→ Inbound rules
→ Edit inbound rules
```

작업 전 기록해 둔 원래 규칙을 다시 추가.

예:

```text
Type        Custom TCP
Port        8000
Source      0.0.0.0/0
```

저장.

서비스 정상 복귀 확인 후 원인 분석.

---

# 38. 최종 권장 예시 — HOME-ALB-SG

최종 예시:

```text
Inbound

HTTP
TCP 80
0.0.0.0/0

HTTPS
TCP 443
0.0.0.0/0
```

IPv6 서비스를 실제 지원한다면:

```text
::/0
```

규칙 존재 여부도 별도로 확인.

IPv6를 사용하지 않는다면 불필요하게 열려 있지 않은지 확인.

---

# 39. 최종 권장 예시 — MAIN-EC2-SG

현재 프로젝트 구조 기준 예:

```text
Inbound

HTTP
TCP 80
Source = HOME-ALB-SG

SSH
TCP 22
Source = 현재 CI/CD 정책에 맞는 범위
```

없어야 하는 대표 전체 공개:

```text
❌ 3306 → 0.0.0.0/0
❌ 9022 → 0.0.0.0/0
❌ 80 → 0.0.0.0/0
```

443은 ALB TLS 종료 구조가 확실하다면 메인 EC2에서 제거 가능.

---

# 40. 최종 권장 예시 — ML-SG

```text
Inbound

Custom TCP
TCP 8000
Source = MAIN-EC2-SG

SSH
TCP 22
Source = 현재 CI/CD 정책에 맞는 범위
```

없어야 함:

```text
❌ 8000 → 0.0.0.0/0
```

---

# 41. 최종 권장 예시 — PASSWORDLESS-SG

정확한 최종값은 실제 Passwordless 통신 주체를 확인해야 하지만 방향은:

```text
8143
→ 관리자 IP/32

11040
→ 가능하면 MAIN-EC2-SG

22
→ 관리자 IP/32가 기본
   단 현재 CD/관리 구조 확인

8080 / 8443 / 12010 / 15010
→ 실제 사용 주체 확인 후 필요한 Source만
```

---

# 42. 최종 테스트 — 보안그룹 변경 후 전체 서비스

Security Group 작업이 전부 끝났으면 최종 통합 테스트를 다시 한 번 수행.

---

## 42-1. 기본 서비스

```text
https://example.com
```

- [ ] 홈 정상
- [ ] 로그인 정상
- [ ] OAuth 사용 시 정상
- [ ] 일반 매물 목록 정상
- [ ] 상세 정상

---

## 42-2. DB 기능

- [ ] 회원 조회 정상
- [ ] 매물 조회 정상
- [ ] 관심매물 정상
- [ ] 추천 취향 DB 조회 정상
- [ ] 관리자 DB 조회 정상

---

## 42-3. ML

메인 EC2:

```bash
curl http://<ML_EC2_PRIVATE_IP>:8000/health
```

- [ ] `{"status":"ok"}`

서비스:

- [ ] SALE AI 예측
- [ ] JEONSE AI 예측
- [ ] MONTHLY AI 예측
- [ ] 추천 페이지
- [ ] 동네 분석
- [ ] `/admin/models`

---

## 42-4. Passwordless

- [ ] Passwordless 등록
- [ ] Passwordless 인증
- [ ] Passwordless 로그인
- [ ] 관리자 페이지 필요 시 관리자 IP에서 접근

---

## 42-5. ALB

```text
EC2
→ Target Groups
```

- [ ] Target Healthy
- [ ] HTTPS 도메인 정상
- [ ] HTTP → HTTPS redirect 정상

---

## 42-6. 배포

- [ ] Spring GitHub Actions CI/CD 정상
- [ ] Python ML GitHub Actions CI/CD 정상

SSH 22 정책을 건드렸다면 반드시 실제 CD까지 확인.

---

# 43. 변경 완료 후 하지 말아야 할 것

보안 정리가 끝난 뒤 개발 편의 때문에 다시:

```text
3306 → 0.0.0.0/0
9022 → 0.0.0.0/0
8000 → 0.0.0.0/0
Main 80 → 0.0.0.0/0
```

로 장기간 되돌리지 않음.

잠깐 디버깅 때문에 열었으면:

```text
작업 완료
→ 즉시 규칙 제거
```

함.

---

# 44. 최종 체크리스트

## 사전 확인

- [ ] MAIN / ML / ALB / Passwordless SG ID 기록
- [ ] 각 EC2 Private IP 기록
- [ ] 필요한 Public IP / Elastic IP 기록
- [ ] 기존 Inbound 규칙 스크린샷 저장
- [ ] 현재 서비스 정상 상태 확인 후 시작

## ALB

- [ ] `HOME-ALB-SG` 80 인터넷 공개
- [ ] `HOME-ALB-SG` 443 인터넷 공개
- [ ] 사용하지 않는 포트 없음

## 메인 EC2

- [ ] 80 Source = `HOME-ALB-SG`
- [ ] 9022 `0.0.0.0/0` 없음
- [ ] 3306 `0.0.0.0/0` 없음
- [ ] 불필요한 EC2 443 규칙 제거 여부 확인
- [ ] Spring/DB 서비스 정상

## ML EC2

- [ ] 8000 Source = 메인 EC2 SG
- [ ] 8000 `0.0.0.0/0` 없음
- [ ] Spring `ML_BASE_URL`이 ML Private IP를 사용
- [ ] 메인 EC2 → ML `/health` 정상
- [ ] AI 시세예측 정상
- [ ] 추천 정상
- [ ] 관리자 ML 상태 정상

## MySQL Workbench

- [ ] 3306 인터넷 전체 공개 없음
- [ ] 필요 시 `Standard TCP/IP over SSH` 사용
- [ ] 직접 3306 사용 시 내 IP/32만 임시 사용
- [ ] 작업 후 임시 3306 규칙 삭제

## Passwordless

- [ ] `PASSWORDLESS_AUTH_SERVER_URL` 실제 호출 주소 확인
- [ ] 11040 최소 권한 검토
- [ ] 8143 관리자 IP/32
- [ ] 8080 실제 사용 주체 확인
- [ ] 8443 실제 사용 주체 확인
- [ ] 12010 실제 사용 주체 확인
- [ ] 15010 실제 사용 주체 확인
- [ ] 포트 하나 수정할 때마다 실제 인증 테스트

## SSH

- [ ] 현재 Spring CD가 SSH를 사용하는지 알고 있음
- [ ] 현재 Python CD가 SSH를 사용하는지 알고 있음
- [ ] GitHub-hosted Runner는 내 IP가 아니라는 점 확인
- [ ] SSH Source 변경 시 MobaXterm 테스트
- [ ] SSH Source 변경 시 실제 GitHub CD 테스트
- [ ] 향후 고정 Runner/SSM 등을 쓰면 22를 더 좁힐 수 있음

## AWS 리소스

- [ ] 사용하지 않는 Elastic IP 확인
- [ ] 사용하지 않는 Public IPv4 필요 여부 확인
- [ ] 불필요한 Security Group 규칙 없음

## 마지막 전체 테스트

- [ ] `https://example.com` 정상
- [ ] 로그인 정상
- [ ] DB 기능 정상
- [ ] SALE AI 예측 정상
- [ ] JEONSE AI 예측 정상
- [ ] MONTHLY AI 예측 정상
- [ ] 맞춤추천 정상
- [ ] 동네 분석 정상
- [ ] 관리자 `/admin/models` 정상
- [ ] Passwordless 정상
- [ ] ALB Target Healthy
- [ ] Spring CI/CD 정상
- [ ] Python ML CI/CD 정상

---

# 45. 최종 완료 상태

최종적으로 다음 구조가 되면 됨.

```text
인터넷 사용자
      │
      ├── HTTP/HTTPS
      ▼
HOME-ALB-SG
  80 / 443
      │
      │ Source SG 참조
      ▼
MAIN-EC2-SG
  80 only from ALB
      │
      ├── localhost/host network → Spring
      ├── localhost/host network → MySQL
      │
      └── Private IP :8000
               │
               ▼
             ML-SG
       8000 only from MAIN-EC2-SG
```

그리고:

```text
3306 인터넷 공개 ❌
9022 인터넷 공개 ❌
ML 8000 인터넷 공개 ❌
메인 EC2 80 인터넷 직접 공개 ❌
ALB 80/443 인터넷 공개 ✅
```

Passwordless는 실제 통신 주체에 따라 필요한 포트만 남기고,
SSH 22는 현재 GitHub Actions 배포 구조 때문에 별도 예외 정책으로 관리함.

이 상태가 현재 전세역전 프로젝트에서 목표로 하는 **운영 전 Security Group 최소 권한화 상태**임.
