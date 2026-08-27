# 전세역전 Terraform — 다른 AWS 계정 완전 재현 실습 가이드 (Terraform 완전 초보 따라하기 버전)

> **목적**  
> 기존 전세역전 AWS 운영 환경을 지우거나 Terraform으로 갈아엎는 것이 목적이 아님.  
> **기존 AWS와 기존 GitHub Actions CI/CD 파일은 그대로 유지**하고, 별도의 Terraform 코드를 추가하여 **팀원 AWS 계정에 동일한 논리 구조를 새로 재현**한 뒤, 새 인프라 값으로 GitHub Secrets만 맞추고 기존 CI/CD를 다시 실행하여 서비스가 재배포되는 것까지 직접 경험하는 실습임.
>
> 이 문서를 **위에서 아래로 순서대로** 따라가면 되도록 작성함. 별도 Terraform 가이드를 찾지 않아도 되도록 코드, 실행 명령, 검증, 오류 대응, 정리, 선택적 데이터 이전, 이력서/면접 설명까지 포함함.

---


# -1. 이 가이드를 사용하는 방법 — 먼저 3분만 읽기

이 문서는 **Terraform을 처음 보는 사람도 바로 실습을 시작할 수 있게** 작성함.

따라서 Terraform 이론을 먼저 공부하고 시작할 필요가 없음.

이 문서의 진행 방식은 다음과 같음.

```text
필요한 개념이 처음 등장
        ↓
그 자리에서 짧게 설명
        ↓
바로 파일 작성 또는 명령 실행
        ↓
무엇이 생겼는지 확인
        ↓
정상 결과 확인 후 다음 단계
```

즉 다음처럼 이론을 먼저 몰아서 공부하지 않음.

```text
Terraform 이론 1시간
→ Provider 공부
→ State 공부
→ Variable 공부
→ 아직 AWS는 하나도 안 만듦
```

대신 실제 작업에 필요한 순간에 필요한 만큼만 설명함.

---

## -1-1. 이 문서에서 작업 종류를 구분하는 법

앞으로 각 단계 시작 부분에 **작업 정보**를 표시함.

### ① 터미널 명령어

예:

```text
terraform init
aws sts get-caller-identity
```

이런 코드는 **터미널에 입력해서 실행하는 명령어**임.

### ② 파일 생성 / 파일 수정

예:

```text
terraform/providers.tf
terraform/network.tf
terraform/scripts/main-init.sh.tftpl
```

이런 단계에서는 **파일을 만들고, 코드 블록의 내용을 그 파일 안에 붙여넣음.**

코드 블록을 터미널에 붙여넣는 것이 아님.

### ③ AWS Console 작업

예:

```text
AWS Console
→ IAM
→ Users
```

브라우저에서 AWS Console에 들어가 직접 클릭하는 작업임.

### ④ GitHub 웹 작업

예:

```text
GitHub Repository
→ Settings
→ Secrets and variables
→ Actions
```

GitHub 웹사이트에서 하는 작업임.

### ⑤ 외부 서비스 웹 작업

Passwordless Alliance Members처럼 AWS나 GitHub가 아닌 별도 웹사이트에서 하는 작업임.

---

## -1-2. 터미널은 PyCharm CMD만 사용할 필요 없음

이 가이드에서는 **특정 터미널을 강제하지 않음.**

다음 중 편한 것을 사용하면 됨.

```text
Windows Terminal
명령 프롬프트(CMD)
PowerShell
PyCharm Terminal
IntelliJ Terminal
VS Code Terminal
```

Terraform과 AWS CLI의 대부분 명령은 어느 터미널에서 실행해도 같음.

예:

```text
terraform init
terraform plan
terraform apply
aws sts get-caller-identity
```

단, `copy`처럼 CMD와 PowerShell의 문법이 다른 명령은 **해당 단계에서 두 방법을 따로 표시**함.

---

## -1-3. "작업 위치"가 중요한 이유

명령마다 실행 위치가 다름.

예를 들어:

```text
aws configure --profile rentversal-source
```

는 현재 폴더의 파일을 사용하지 않으므로 **어느 폴더에서 실행해도 됨.**

반면:

```text
terraform init
```

은 현재 폴더의 `.tf` 파일들을 읽으므로 반드시:

```text
ICT_Final_Project\terraform
```

폴더에서 실행해야 함.

앞으로 위치가 중요한 단계에는 **왜 그 위치에서 실행해야 하는지까지 같이 설명함.**

---

## -1-4. 앞으로 자주 보게 될 파일 확장자

지금 전부 외울 필요는 없음. 실제로 처음 사용할 때 다시 설명함.

| 확장자/파일     | 정체                  | 어디에 쓰나                             |
| ---------- | ------------------- | ---------------------------------- |
| `.tf`      | Terraform 설정 파일     | VPC, EC2, ALB 등의 인프라 정의            |
| `.tfvars`  | Terraform 변수 실제값 파일 | IP, 이메일, Profile 이름 등의 실행값         |
| `.tftpl`   | Template 파일         | EC2 첫 부팅 때 실행할 Bash Script의 원본     |
| `.tfstate` | Terraform State     | Terraform 코드와 실제 AWS 리소스의 연결 상태 저장 |
| `.pem`     | SSH Private Key     | GitHub Actions 또는 SSH에서 EC2 인증     |
| `.hcl`     | Terraform 관련 설정 형식  | `.terraform.lock.hcl` 등            |
|            |                     |                                    |

---

## -1-5. AWS CLI와 Terraform은 서로 다른 프로그램

둘 다 터미널에서 쓰기 때문에 처음에는 헷갈리기 쉬움.

### AWS CLI

명령이 보통:

```text
aws ...
```

로 시작함.

예:

```text
aws sts get-caller-identity
```

AWS 계정 정보를 확인하거나 AWS API에 직접 명령할 때 사용함.

### Terraform CLI

명령이:

```text
terraform ...
```

로 시작함.

예:

```text
terraform plan
```

`.tf` 파일에 작성한 인프라 정의를 읽어서 실제 AWS와 비교하고 생성/수정/삭제할 때 사용함.

이번 실습에서는:

```text
AWS CLI
→ 어떤 AWS 계정에 연결됐는지 확인

Terraform
→ 그 AWS 계정에 인프라를 코드로 생성
```

이라는 역할 분담으로 이해하면 됨.

---

## -1-6. 모르는 용어가 나와도 멈추지 않기

`Provider`, `Resource`, `Variable`, `State`, `Output`, `user_data` 같은 용어는 지금 외우지 않아도 됨.

**각 용어가 실제로 처음 필요한 단계에서 바로 설명함.**

맨 마지막에는 면접 복습용 **Terraform 용어사전**도 추가함.

---

# 0. 이 실습의 최종 성공 기준

최종적으로 다음 흐름이 성립하면 성공임.

```text
[기존 AWS 계정]
example.com 운영 환경
    │
    │ 기존 코드는 그대로
    │ 기존 GitHub Actions YAML도 그대로
    │
    └───────────────┐
                    │
                    ▼
              Terraform 코드
                    │
                    ▼
[팀원 AWS 계정]
VPC / Subnet / IGW / Route Table
Security Groups
Main EC2 / ML EC2 / Passwordless EC2
ALB / Target Group / Listener
Route 53 / ACM
S3 / IAM
EIP
Docker
Main EC2 MySQL
Passwordless X1280
        ↓
GitHub Secrets를 새 값으로 설정
        ↓
기존 React / Spring / Python CI/CD 실행
        ↓
React + Nginx / Spring Boot / FastAPI 배포
        ↓
https://tf.example.com 로 새 환경 접속
```

**중요:** MySQL 안의 기존 회원/매물 데이터, 기존 S3 Object, 기존 Passwordless 내부 데이터는 Terraform 재현 성공 조건에 포함하지 않음. 필요할 때만 이 문서 뒤쪽의 **선택적 데이터 이전** 장을 사용함.

---

# 1. 프로젝트 실제 구조와 Terraform에서 재현할 범위

현재 프로젝트에서 유지해야 하는 핵심 구조는 다음과 같음.

```text
Region: ap-northeast-2

HOME-VPC 10.250.0.0/16
├─ HOME-PUBLIC-SBN-2A 10.250.1.0/24 / ap-northeast-2a
│  ├─ Main EC2
│  │  ├─ React + Nginx :80
│  │  ├─ Spring Boot :9022
│  │  └─ MySQL :3306
│  ├─ ML EC2
│  │  └─ FastAPI :8000
│  └─ Passwordless EC2
│     └─ Passwordless X1280
│
└─ HOME-PUBLIC-SBN-2C 10.250.2.0/24 / ap-northeast-2c
   └─ ALB Multi-AZ용 두 번째 Public Subnet, EC2 없음

Internet Gateway
HOME-PUBLIC-RT
0.0.0.0/0 -> IGW

HOME-ALB
├─ Subnet 2A
├─ Subnet 2C
└─ HOME-ALB-TG :80 -> Main EC2 :80

Route 53
ACM
S3
```

애플리케이션 연결은 다음을 유지함.

```text
사용자 -> HTTPS :443 -> ALB -> Target Group -> Main EC2 :80
React/Nginx -> /api Reverse Proxy -> Spring Boot :9022
Spring Boot -> MySQL :3306
Spring Boot -> ML EC2 Private IP :8000
Spring Boot -> Passwordless EC2
Spring Boot -> S3
```

다음 서비스는 현재 프로젝트 구조에 없으므로 **Terraform 실습에서도 추가하지 않음**.

```text
Private Subnet
NAT Gateway
RDS
CloudFront
Lambda
API Gateway
ECS
EKS
Kubernetes
Auto Scaling Group
```

---

# 2. 무엇을 Terraform이 자동화하고, 무엇이 수동으로 남는가

## 2-1. Terraform 자동화 대상

| 대상 | 처리 |
|---|---|
| VPC / Subnet 2A / Subnet 2C | Terraform |
| IGW / Route Table / Association | Terraform |
| Security Group 4종 | Terraform |
| Main / ML / Passwordless EC2 | Terraform |
| Main / ML / Passwordless EIP | Terraform |
| EC2 Key Pair | Terraform |
| Docker 설치 | EC2 `user_data` 자동화 |
| 3GB swap | EC2 `user_data` 자동화 |
| Main EC2 MySQL 8.0 | EC2 `user_data` 자동화 |
| Passwordless X1280 Docker | EC2 `user_data` 자동화 |
| Passwordless Let's Encrypt SSL | EC2 `user_data` 자동화 |
| ALB / Target Group / Target Attachment | Terraform |
| HTTP -> HTTPS Redirect / HTTPS Listener | Terraform |
| Route 53 child Hosted Zone | Terraform |
| 원본 계정의 child-zone NS 위임 | **Cross-account Terraform** |
| ACM 인증서 요청 | Terraform |
| ACM DNS 검증 레코드 | Terraform |
| ACM 검증 완료 후 ALB 연결 | Terraform |
| S3 Bucket / 공개 읽기 정책 | Terraform |
| S3 전용 IAM User / Access Key | Terraform |

## 2-2. 사람이 해야 하는 것

Terraform/AWS가 아닌 **외부 서비스의 최초 등록 절차**만 사람이 함.

```text
Passwordless Members 사이트 로그인
서비스 생성/도메인 검증
setting.ap 다운로드
Passwordless 관리자 페이지에 setting.ap 업로드
Server ID / Server Key 발급
API 종류 REST 설정
발급값을 GitHub Secrets에 입력
```

그리고 GitHub Secrets 입력/기존 CI/CD 실행은 GitHub 쪽 작업이므로 직접 함.

## 2-3. 선택 사항

```text
기존 MySQL 데이터 이전
기존 S3 Object 이전
```

없어도 Terraform 실험 성공임.

---

# 3. ACM과 Passwordless SSL을 헷갈리지 않기

이 프로젝트에는 TLS가 두 군데 있음.

### Main 서비스

```text
https://tf.example.com
        ↓
ALB :443
        ↓
ACM 인증서
```

이 부분은 **Terraform + ACM + Route53 DNS Validation으로 전부 자동화**함.

### Passwordless

```text
https://auth.tf.example.com:8143
        ↓
Passwordless EC2 직접 접근
        ↓
X1280 자체 SSL
```

Passwordless는 현재 ALB 뒤에 있지 않으므로 **Main ALB에 연결한 ACM 인증서를 그대로 사용할 수 없음**. 중간 프로젝트에서 실제로 했던 것처럼 Let's Encrypt 인증서를 EC2에서 발급하여 X1280에 넣어야 함.

다만 이번에는 MobaXterm으로 certbot/openssl/keytool 명령을 사람이 치지 않고, `user_data`가 자동으로 수행하도록 만들었음.

---

# 4. 왜 테스트 도메인을 `tf.example.com`로 쓰는가

기존 운영 도메인 `example.com`는 이미 원본 AWS 계정에서 사용 중이므로 팀원 계정에서 같은 DNS 권한을 동시에 갖게 만들면 안 됨.

따라서 재현 환경에서는 다음처럼 분리함.

```text
원본 운영 계정
example.com
www.example.com
auth.example.com

팀원 Terraform 계정
tf.example.com
www.tf.example.com
auth.tf.example.com
```

핵심은 **도메인 문자열만 실험용 하위 도메인으로 달라지고, DNS -> ALB / auth -> EIP라는 구조는 동일**하다는 점임.

그리고 `tf.example.com`의 NS 위임도 콘솔에서 수동으로 만들지 않고 Terraform에서 AWS Provider를 두 개 사용하여 자동화함.

```text
source provider = 기존 example.com 계정
target provider = 팀원 실험 계정
```

---

# 5. 시작 전 반드시 확인할 것

## 5-1. 비용

이 실습은 실제 AWS 리소스를 만듦.

특히 EC2 3대, ALB, Public IPv4/EIP, Route 53 Hosted Zone 등에 비용이 발생할 수 있으므로 **실습 완료 후 `terraform destroy`를 반드시 실행**함.

## 5-2. GitHub Secrets를 바로 덮어쓰기 전에

GitHub Repository Secret은 값을 저장한 뒤 UI에서 원래 값을 다시 볼 수 없음.

따라서 가장 안전한 방법은:

```text
기존 운영 Repository
→ 기존 Secrets 그대로 보존

Terraform 실험용 Repository / private copy
→ CI/CD YAML 파일은 동일
→ 팀원 AWS용 Secrets만 등록
```

임.

**CI/CD 파일을 바꾸라는 뜻이 아님. 동일한 YAML을 다른 테스트 Repository에서 실행하는 방식임.**

정말 기존 Repository Secret을 임시 변경할 거라면 기존 값들을 이미 안전하게 별도 보관하고 있을 때만 진행함.

---

# 6. Terraform과 AWS CLI를 실행할 PC 준비

이 단계에서는 아직 AWS 리소스를 만들지 않음.

먼저 내 PC에서 다음 두 프로그램을 사용할 수 있는지만 확인함.

```text
Terraform CLI
AWS CLI
```

## 6-1. Terraform 설치 여부 확인

> **이 단계의 작업 정보**
> - **작업 종류:** 터미널 명령어 실행
> - **작업 위치:** 위치 무관
> - **사용 도구:** CMD / PowerShell / Windows Terminal / IDE 내장 Terminal 모두 가능
> - **왜 이 위치/도구를 쓰나?:** `terraform -version`은 현재 폴더의 프로젝트 파일을 사용하지 않고 PC에 설치된 Terraform 프로그램 자체를 확인하는 명령이기 때문임.

터미널을 하나 열고 실행:

```text
terraform -version
```

정상 예:

```text
Terraform v1.x.x
on windows_amd64
```

버전 숫자가 출력되면 Terraform이 설치되어 있으므로 다음 단계로 넘어감.

### `terraform` 명령을 찾을 수 없다고 나오는 경우

Windows에서 `winget`을 사용할 수 있다면:

```text
winget install --id Hashicorp.Terraform --exact
```

설치가 끝나면 **열려 있던 터미널을 닫고 새로 열어야 PATH가 반영될 수 있음.**

다시:

```text
terraform -version
```

실행.

**다음 단계로 넘어가는 조건**

- [ ] `terraform -version` 실행 성공
- [ ] Terraform 버전이 화면에 출력됨

---

## 6-2. AWS CLI 설치 여부 확인

> **이 단계의 작업 정보**
> - **작업 종류:** 터미널 명령어 실행
> - **작업 위치:** 위치 무관
> - **사용 도구:** CMD / PowerShell / Windows Terminal / IDE 내장 Terminal 모두 가능
> - **왜 이 위치/도구를 쓰나?:** `aws --version` 역시 현재 프로젝트 파일이 아니라 PC에 설치된 AWS CLI 자체를 확인하는 명령이기 때문임.

실행:

```text
aws --version
```

정상 예:

```text
aws-cli/2.x.x ...
```

명령을 찾을 수 없다면 Windows에서:

```text
winget install --id Amazon.AWSCLI --exact
```

설치 후 터미널을 다시 열고:

```text
aws --version
```

확인.

**다음 단계로 넘어가는 조건**

- [ ] `aws --version` 실행 성공
- [ ] AWS CLI 버전이 화면에 출력됨

---

## 6-3. 잠깐 이해하기 — 지금 왜 AWS CLI도 필요한가

Terraform이 AWS를 만들려면:

```text
Terraform
   ↓
AWS Provider
   ↓
"어느 AWS 계정에 접속할지" 인증정보 필요
```

함.

이번 실습에서는 AWS CLI Profile에 인증정보를 저장하고 Terraform이 그 Profile을 사용함.

따라서 다음 장에서:

```text
rentversal-source
rentversal-target
```

라는 AWS CLI Profile 두 개를 만들 것임.

---

# 7. AWS 계정 두 개를 CLI Profile로 준비

이번 Terraform 실습에서는 AWS 계정을 두 개 사용함.

```text
rentversal-source
= 현재 example.com Hosted Zone이 있는 기존 AWS 계정

rentversal-target
= Terraform으로 새 인프라를 만들 팀원 AWS 계정
```

## 7-0. 잠깐 이해하기 — AWS CLI Profile이 뭔가

한 PC에서 AWS 계정을 여러 개 사용하면:

```text
"지금 명령을 어느 AWS 계정에 실행하는 건데?"
```

라는 문제가 생김.

그래서 AWS CLI는 인증정보 묶음에 이름을 붙여 저장할 수 있음.

이 이름이 **Profile**임.

이번에는:

```text
rentversal-source
rentversal-target
```

두 이름을 사용할 것임.

나중에:

```text
aws sts get-caller-identity --profile rentversal-source
```

라고 하면 source 계정으로 실행하고,

```text
aws sts get-caller-identity --profile rentversal-target
```

이라고 하면 target 계정으로 실행함.

Terraform도 똑같이 이 Profile 이름을 사용함.

---

## 7-1. 원본(source) AWS 계정용 IAM Access Key 준비

> **이 단계의 작업 정보**
> - **작업 종류:** AWS Console 웹 작업
> - **작업 위치:** 로컬 폴더 위치와 관계없음
> - **사용 도구:** 웹 브라우저 + AWS Console
> - **대상 계정/환경:** 현재 `example.com` Route 53 Hosted Zone이 있는 기존 AWS 계정
> - **왜 이 위치/도구를 쓰나?:** Access Key는 프로젝트 폴더에서 만드는 파일이 아니라 AWS IAM에서 발급하는 인증정보이기 때문임.

### 이 단계의 목적

Terraform이 나중에 **기존 AWS 계정의 `example.com` Hosted Zone에 `tf.example.com` NS 위임 레코드를 만들 수 있게** source 계정 인증정보를 준비함.

### 먼저 주의

```text
AWS Root 계정 Access Key 생성
```

은 하지 않음.

IAM 사용자의 Access Key를 사용함.

### AWS Console에서 진행

기존 AWS 계정으로 로그인한 뒤:

```text
AWS Console
→ IAM
→ Users(사용자)
→ Terraform 실습에 사용할 IAM 사용자 선택
→ Security credentials(보안 자격 증명)
→ Access keys(액세스 키)
→ Create access key(액세스 키 만들기)
```

AWS Console 버전에 따라 버튼 이름 위치가 조금 다를 수 있지만 핵심은 **IAM 사용자의 Access Key ID와 Secret Access Key를 발급**하는 것임.

발급되면 두 값이 생김.

```text
Access Key ID
Secret Access Key
```

**Secret Access Key는 생성 직후에만 다시 확인할 수 있는 경우가 있으므로 안전한 곳에 임시 보관함.**

이 source 사용자에는 최소한 다음 작업이 가능해야 함.

```text
Route 53 Hosted Zone 조회
example.com Hosted Zone의 Record 생성/수정/삭제
```

실습용 계정/사용자 권한을 어떻게 세분화할지 확신이 없다면 팀원/계정 소유자와 권한 범위를 먼저 확인함.

---

## 7-2. 원본 계정을 `rentversal-source` Profile로 PC에 등록

> **이 단계의 작업 정보**
> - **작업 종류:** 터미널 명령어 실행 + 대화형 입력
> - **작업 위치:** 위치 무관
> - **사용 도구:** CMD / PowerShell / Windows Terminal / IDE 내장 Terminal 모두 가능
> - **대상 계정/환경:** 기존 source AWS 계정
> - **왜 이 위치/도구를 쓰나?:** `aws configure`는 현재 프로젝트 파일이 아니라 Windows 사용자 홈의 AWS CLI 설정에 Profile을 저장하는 명령이기 때문임.

터미널에 **아래 한 줄만 먼저 입력**하고 Enter:

```text
aws configure --profile rentversal-source
```

> 아래의 `AWS Access Key ID [None]:` 같은 문장은 직접 입력하는 명령어가 아님.  
> 위 명령을 실행하면 **AWS CLI가 자동으로 하나씩 질문함.**

### 첫 번째 질문

터미널에:

```text
AWS Access Key ID [None]:
```

가 나오면 7-1에서 발급받은 **Access Key ID** 입력 → Enter.

### 두 번째 질문

```text
AWS Secret Access Key [None]:
```

가 나오면 같은 Access Key의 **Secret Access Key** 입력 → Enter.

### 세 번째 질문

```text
Default region name [None]:
```

입력:

```text
ap-northeast-2
```

→ Enter.

### 네 번째 질문

```text
Default output format [None]:
```

입력:

```text
json
```

→ Enter.

실제 화면 흐름은 대략 다음과 같음.

```text
aws configure --profile rentversal-source

AWS Access Key ID [None]: <여기에 Access Key ID 입력>
AWS Secret Access Key [None]: <여기에 Secret Access Key 입력>
Default region name [None]: ap-northeast-2
Default output format [None]: json
```

### 이 명령을 실행하면 어디에 저장되나

AWS CLI는 현재 프로젝트 폴더가 아니라 **현재 Windows 사용자의 홈 폴더 아래 `.aws` 설정 영역**에 Profile을 저장함.

개념적으로:

```text
사용자 홈
└─ .aws
   ├─ credentials
   └─ config
```

에 `rentversal-source` 설정이 저장됨.

이 파일을 직접 수정할 필요는 없음.

### 등록 확인

실행 위치는 여전히 위치 무관.

```text
aws sts get-caller-identity --profile rentversal-source
```

정상 예:

```json
{
    "UserId": "...",
    "Account": "YOUR_AWS_ACCOUNT_ID",
    "Arn": "arn:aws:iam::YOUR_AWS_ACCOUNT_ID:user/YOUR_IAM_USER_NAME"
}
```

**정상 확인 포인트**

- [ ] 오류 없이 JSON 출력
- [ ] `Account`가 기존 source AWS 계정 ID임
- [ ] `Arn`이 의도한 IAM 사용자임

---

## 7-3. 팀원(target) AWS 계정용 IAM Access Key 준비

> **이 단계의 작업 정보**
> - **작업 종류:** AWS Console 웹 작업
> - **작업 위치:** 로컬 폴더 위치와 관계없음
> - **사용 도구:** 웹 브라우저 + AWS Console
> - **대상 계정/환경:** Terraform으로 새 환경을 만들 팀원 AWS 계정
> - **왜 이 위치/도구를 쓰나?:** 새 인프라를 만들 target 계정의 인증정보는 그 target AWS 계정 IAM에서 발급해야 하기 때문임.

팀원 AWS 계정에서도 **Root Access Key를 만들지 않고 IAM 사용자**를 사용함.

이번 실습의 target 사용자는 Terraform이 다음처럼 많은 종류의 리소스를 생성/삭제해야 함.

```text
VPC / Subnet / Route Table / IGW
Security Group
EC2 / EIP
ALB / Target Group
Route 53
ACM
S3
IAM User / Access Key
```

따라서 실험 전용 AWS 계정에서 짧게 검증하는 경우에는 **Terraform 실습 전용 IAM 사용자**를 만들고 필요한 생성/삭제 권한을 부여한 뒤, 실습이 끝나면 `terraform destroy` 후 Access Key까지 폐기하는 방식이 단순함.

AWS Console에서 source와 마찬가지로:

```text
IAM
→ Users
→ 실습용 IAM 사용자
→ Security credentials
→ Create access key
```

로 Access Key ID / Secret Access Key를 준비함.

---

## 7-4. 팀원 계정을 `rentversal-target` Profile로 PC에 등록

> **이 단계의 작업 정보**
> - **작업 종류:** 터미널 명령어 실행 + 대화형 입력
> - **작업 위치:** 위치 무관
> - **사용 도구:** CMD / PowerShell / Windows Terminal / IDE 내장 Terminal 모두 가능
> - **대상 계정/환경:** 팀원 target AWS 계정
> - **왜 이 위치/도구를 쓰나?:** source Profile과 마찬가지로 현재 폴더가 아니라 PC의 AWS CLI Profile 저장소에 인증정보를 등록하기 때문임.

실행:

```text
aws configure --profile rentversal-target
```

그 다음 질문에 순서대로:

```text
AWS Access Key ID [None]:
→ 팀원 target 계정 Access Key ID

AWS Secret Access Key [None]:
→ 팀원 target 계정 Secret Access Key

Default region name [None]:
→ ap-northeast-2

Default output format [None]:
→ json
```

입력.

등록 확인:

```text
aws sts get-caller-identity --profile rentversal-target
```

---

## 7-5. source와 target이 정말 다른 AWS 계정인지 확인

> **이 단계의 작업 정보**
> - **작업 종류:** 터미널 명령어 실행
> - **작업 위치:** 위치 무관
> - **사용 도구:** 어떤 터미널이든 가능
> - **대상 계정/환경:** source / target 두 계정
> - **왜 이 위치/도구를 쓰나?:** AWS STS에서 현재 Profile이 가리키는 Account ID를 조회하는 명령이라 프로젝트 폴더가 필요하지 않음.

먼저 source:

```text
aws sts get-caller-identity --profile rentversal-source
```

다음 target:

```text
aws sts get-caller-identity --profile rentversal-target
```

두 결과의:

```text
"Account": "..."
```

값이 서로 달라야 함.

예:

```text
source Account = YOUR_SOURCE_AWS_ACCOUNT_ID
target Account = YOUR_TARGET_AWS_ACCOUNT_ID
```

**다음 단계로 넘어가는 조건**

- [ ] source Profile 조회 성공
- [ ] target Profile 조회 성공
- [ ] source/target Account ID가 서로 다름
- [ ] source가 실제 `example.com`를 관리하는 계정임
- [ ] target이 팀원 실험 계정임

---

# 8. 관리자 IP 확인

> **이 단계의 작업 정보**
> - **작업 종류:** 터미널 명령어 실행
> - **작업 위치:** 위치 무관
> - **사용 도구:** 인터넷 접속 가능한 아무 터미널
> - **대상 계정/환경:** 로컬 PC
> - **왜 이 위치/도구를 쓰나?:** 현재 PC의 공인 IP를 외부 서비스에 조회하는 명령이라 프로젝트 폴더와 관계없음.

### 왜 내 공인 IP가 필요한가

Passwordless 관리자 페이지와 점검용 SSH를 인터넷 전체에 열지 않고:

```text
내 PC의 공인 IP/32
```

에서만 접근하도록 Security Group을 만들기 위해 사용함.

예를 들어 결과가:

```text
203.0.113.10
```

이면 Terraform에는:

```text
203.0.113.10/32
```

로 입력함.


Passwordless 관리자 페이지 `:8143`과 Passwordless EC2 SSH는 인터넷 전체에 열지 않고 현재 PC IP만 허용할 것임.

터미널 예시(CMD):

```cmd
curl https://checkip.amazonaws.com
```

예:

```text
203.0.113.10
```

그러면 Terraform 값은:

```text
203.0.113.10/32
```

으로 사용함.

---

# 9. 프로젝트에 Terraform 폴더 만들기

> **이 단계의 작업 정보**
> - **작업 종류:** 프로젝트 폴더/하위 폴더 생성
> - **작업 위치:** `ICT_Final_Project` 프로젝트 루트
> - **사용 도구:** 파일 탐색기 / IDE Project 창 / 터미널 중 편한 방법
> - **대상 계정/환경:** 로컬 프로젝트
> - **왜 이 위치/도구를 쓰나?:** Terraform 코드를 기존 애플리케이션 코드와 분리하면서도 같은 Git 저장소에서 관리하기 위해 프로젝트 루트 바로 아래 `terraform` 폴더를 만들기 때문임.

### 먼저 현재 위치가 무엇인지 확인

프로젝트를 예를 들어:

```text
D:\ICT_Final_Project
```

에 Clone했다면 **프로젝트 루트**는 위 폴더임.

터미널을 사용할 경우 먼저 이 위치로 이동함.

```text
cd D:\ICT_Final_Project
```

PC마다 Clone 위치가 다르면 본인의 실제 경로를 사용함.

### 이 단계에서 만드는 것은 무엇인가

아직 `.tf` 코드를 실행하는 단계가 아님.

다음 두 폴더만 만드는 단계임.

```text
ICT_Final_Project
└─ terraform
   └─ scripts
```

`terraform`에는 AWS 인프라 코드가 들어가고,
`scripts`에는 EC2 첫 부팅 시 사용할 Linux 초기화 Script Template이 들어감.


프로젝트 루트에서:

```cmd
mkdir terraform
cd terraform
mkdir scripts
```

최종 구조:

```text
terraform/
├─ .gitignore
├─ versions.tf
├─ providers.tf
├─ variables.tf
├─ locals.tf
├─ network.tf
├─ security.tf
├─ keypair.tf
├─ compute.tf
├─ dns.tf
├─ alb.tf
├─ s3.tf
├─ outputs.tf
├─ terraform.tfvars.example
├─ terraform.tfvars          ← 직접 만들지만 Git 커밋 금지
└─ scripts/
   ├─ main-init.sh.tftpl
   ├─ ml-init.sh.tftpl
   └─ passwordless-init.sh.tftpl
```

---

# 10. `.gitignore`

> **이 단계의 작업 정보**
> - **작업 종류:** 새 파일 생성
> - **작업 위치:** `ICT_Final_Project\terraform\.gitignore`
> - **사용 도구:** PyCharm / IntelliJ / VS Code / 메모장 등 텍스트 편집기
> - **대상 계정/환경:** 로컬 프로젝트
> - **직접 실행하는 파일인가?:** 아니오. 실행 파일이 아니라 Git 제외 규칙을 적는 설정 파일임.
> - **왜 이 위치/도구를 쓰나?:** Terraform이 생성하는 State, Private Key, 실제 변수값 같은 민감 파일이 실수로 Git에 올라가지 않도록 `terraform` 폴더 전용 Git 제외 규칙을 두기 때문임.

### 생성 방법

`terraform` 폴더 안에 이름이 정확히:

```text
.gitignore
```

인 파일을 새로 만들고, 아래 코드 블록의 내용을 **파일 안에** 붙여넣음.

> 아래 내용은 터미널 명령어가 아님.


`terraform/.gitignore` 생성 후 복붙.

```gitignore
.terraform/
*.tfstate
*.tfstate.*
*.tfvars
!terraform.tfvars.example
*.pem
crash.log
crash.*.log
tfplan
```

특히 다음은 절대 GitHub에 올리면 안 됨.

```text
terraform.tfvars
*.tfstate
*.pem
```

이번 코드에서는 DB 비밀번호, S3 Secret Access Key, EC2 Private Key 등이 Terraform state와 로컬 파일에 존재할 수 있기 때문임.

반대로 `.terraform.lock.hcl`은 `terraform init` 후 생성되며 **커밋하는 것이 정상**임.

---

# 11. `versions.tf`

> **이 단계의 작업 정보**
> - **작업 종류:** 새 파일 생성 후 내용 작성
> - **작업 위치:** `ICT_Final_Project\terraform\versions.tf`
> - **사용 도구:** PyCharm / IntelliJ / VS Code / 메모장 등 텍스트 편집기
> - **대상 계정/환경:** 로컬 Terraform 프로젝트
> - **직접 실행하는 파일인가?:** 아니오. 이 파일은 Terraform CLI가 나중에 읽는 설정 파일임.
> - **왜 이 위치/도구를 쓰나?:** Terraform 자체의 최소 버전과 사용할 Provider들의 종류/버전 범위를 선언하는 파일임.

### 잠깐 이해하기 — `.tf` 파일이란?

Terraform 설정은 보통 확장자가:

```text
.tf
```

인 파일에 작성함.

`network.tf`, `compute.tf`처럼 여러 파일로 나누더라도 **같은 폴더 안의 `.tf` 파일들을 Terraform이 하나의 설정 묶음으로 읽음.**

따라서 `versions.tf`를 Python처럼 직접 실행하는 것이 아님.

나중에 `terraform plan`, `terraform apply`를 실행하면 Terraform이 이 파일을 포함한 같은 폴더의 모든 `.tf`를 읽음.

### 잠깐 이해하기 — Provider가 왜 필요한가?

Terraform 자체가 AWS 전용 프로그램은 아님.

```text
Terraform
   ↓
AWS Provider
   ↓
AWS API
   ↓
VPC / EC2 / S3 ...
```

처럼 AWS와 연결해주는 플러그인이 **AWS Provider**임.

이 파일에서는 앞으로 사용할:

```text
aws
random
tls
local
```

Provider의 버전 범위를 선언함.

### 지금 할 일

위 경로에 파일을 새로 만들고, 아래에 나오는 코드 블록 전체를 **그 파일 안에 복붙한 뒤 저장**함.

> 아래 HCL 코드는 터미널 명령어가 아님.


```hcl
terraform {
  required_version = ">= 1.13.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.0"
    }
    tls = {
      source  = "hashicorp/tls"
      version = "~> 4.0"
    }
    local = {
      source  = "hashicorp/local"
      version = "~> 2.0"
    }
  }
}
```

이 가이드는 현재 Terraform 1.13+와 AWS Provider 6.x 계열 기준으로 작성함.

---

# 12. `providers.tf`

> **이 단계의 작업 정보**
> - **작업 종류:** 새 파일 생성 후 내용 작성
> - **작업 위치:** `ICT_Final_Project\terraform\providers.tf`
> - **사용 도구:** PyCharm / IntelliJ / VS Code / 메모장 등 텍스트 편집기
> - **대상 계정/환경:** 로컬 Terraform 프로젝트
> - **직접 실행하는 파일인가?:** 아니오. 이 파일은 Terraform CLI가 나중에 읽는 설정 파일임.
> - **왜 이 위치/도구를 쓰나?:** Terraform이 실제로 어느 AWS Region과 어느 AWS CLI Profile을 사용할지 연결하는 파일임.

### 잠깐 이해하기 — `provider`와 `data`가 뭔가?

`provider "aws"`는 쉽게 말해:

```text
"Terraform아, 이 AWS 계정/Region으로 작업해."
```

라는 연결 설정임.

이번 실습은 두 AWS 계정을 쓰므로 AWS Provider도:

```text
기본 aws
→ target 계정

aws.source
→ source 계정
```

두 연결을 사용함.

그리고:

```hcl
data "..." "..."
```

는 **새 리소스를 만드는 것이 아니라 이미 존재하거나 외부에서 제공되는 정보를 조회**하는 문법임.

예를 들어 이 파일의:

```text
data.aws_caller_identity.target
```

은 target 계정 ID를 조회하고,

```text
data.aws_ssm_parameter.ubuntu_2604_ami
```

는 Ubuntu AMI ID를 조회함.

### 지금 할 일

위 경로에 파일을 새로 만들고, 아래에 나오는 코드 블록 전체를 **그 파일 안에 복붙한 뒤 저장**함.

> 아래 HCL 코드는 터미널 명령어가 아님.


```hcl
provider "aws" {
  region  = var.aws_region
  profile = var.target_aws_profile

  default_tags {
    tags = {
      Project   = "Rentversal"
      ManagedBy = "Terraform"
      Purpose   = "CrossAccountReproduction"
    }
  }
}

# 기존 example.com 부모 Hosted Zone이 있는 원본 AWS 계정.
# 이 Provider는 tf.example.com NS 위임 레코드만 자동 생성/삭제하는 데 사용한다.
provider "aws" {
  alias   = "source"
  region  = var.aws_region
  profile = var.source_aws_profile
}

data "aws_caller_identity" "target" {}

# Canonical이 SSM Parameter Store에 공개하는 Ubuntu 26.04 LTS 최신 AMI ID를 사용한다.
data "aws_ssm_parameter" "ubuntu_2604_ami" {
  name = "/aws/service/canonical/ubuntu/server/26.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}
```

여기서 중요한 부분은 Provider가 2개라는 것임.

```text
기본 aws provider
→ 팀원 target 계정

aws.source
→ 기존 example.com DNS를 가진 source 계정
```

Ubuntu AMI는 고정 AMI ID를 사람이 복사하지 않고 Canonical이 AWS SSM Parameter Store에 공개하는 **Ubuntu 26.04 LTS 최신 AMI**를 조회함.

---

# 13. `variables.tf`

> **이 단계의 작업 정보**
> - **작업 종류:** 새 파일 생성 후 내용 작성
> - **작업 위치:** `ICT_Final_Project\terraform\variables.tf`
> - **사용 도구:** PyCharm / IntelliJ / VS Code / 메모장 등 텍스트 편집기
> - **대상 계정/환경:** 로컬 Terraform 프로젝트
> - **직접 실행하는 파일인가?:** 아니오. 이 파일은 Terraform CLI가 나중에 읽는 설정 파일임.
> - **왜 이 위치/도구를 쓰나?:** Region, Profile 이름, IP, Instance Type처럼 환경에 따라 바뀔 수 있는 값을 한 곳에서 정의하는 파일임.

### 잠깐 이해하기 — `variable`이 뭔가?

프로그래밍의 변수와 비슷함.

예를 들어 AWS Region을 코드 여러 곳에:

```text
ap-northeast-2
```

라고 반복해서 쓰는 대신:

```hcl
var.aws_region
```

으로 사용하고 실제 기본값은 `variable "aws_region"`에서 관리함.

이렇게 하면 나중에 환경값을 바꿀 때 코드를 여기저기 수정할 필요가 줄어듦.

### 지금 할 일

위 경로에 파일을 새로 만들고, 아래에 나오는 코드 블록 전체를 **그 파일 안에 복붙한 뒤 저장**함.

> 아래 HCL 코드는 터미널 명령어가 아님.


```hcl
variable "aws_region" {
  description = "AWS Region"
  type        = string
  default     = "ap-northeast-2"
}

variable "source_aws_profile" {
  description = "기존 example.com Hosted Zone이 있는 원본 AWS CLI profile"
  type        = string
  default     = "rentversal-source"
}

variable "target_aws_profile" {
  description = "Terraform으로 새 인프라를 만들 팀원 AWS 계정 profile"
  type        = string
  default     = "rentversal-target"
}

variable "parent_domain" {
  description = "기존 운영 부모 도메인"
  type        = string
  default     = "example.com"
}

variable "test_subdomain" {
  description = "팀원 계정 재현 환경에 위임할 하위 도메인"
  type        = string
  default     = "tf"
}

variable "admin_cidr" {
  description = "Passwordless 관리자/점검용 현재 공인 IP/32. 예: 203.0.113.10/32"
  type        = string
}

variable "cicd_ssh_cidr" {
  description = "기존 GitHub-hosted Actions SSH CD를 그대로 쓰기 위한 22번 접근 CIDR. 단기 실험 기본값은 0.0.0.0/0이며 실험 후 반드시 destroy한다."
  type        = string
  default     = "0.0.0.0/0"
}

variable "passwordless_rest_cidr" {
  description = "현재 도메인 기반 WebClient 호출을 그대로 재현할 경우 Passwordless REST 11040 허용 CIDR. 단기 실험 기본값은 0.0.0.0/0."
  type        = string
  default     = "0.0.0.0/0"
}

variable "letsencrypt_email" {
  description = "Passwordless auth 도메인 Let's Encrypt 인증서 발급/만료 알림 이메일"
  type        = string
}

variable "main_instance_type" {
  type    = string
  default = "t3.micro"
}

variable "ml_instance_type" {
  type    = string
  default = "t3.micro"
}

variable "passwordless_instance_type" {
  type    = string
  default = "t3.small"
}

variable "main_private_ip" {
  type    = string
  default = "10.250.1.10"
}

variable "ml_private_ip" {
  type    = string
  default = "10.250.1.20"
}

variable "passwordless_private_ip" {
  type    = string
  default = "10.250.1.30"
}

variable "mysql_database" {
  type    = string
  default = "rentversal"
}

variable "s3_bucket_prefix" {
  description = "실제 bucket 이름에는 account id + random suffix가 자동으로 붙는다."
  type        = string
  default     = "home-rentversal-bucket-tf"
}
```

`10.250.1.10 / .20 / .30`은 **Terraform 실험에서 재현성을 위해 새로 정한 고정 Private IP**이며 기존 운영 서버의 실제 IP라고 주장하는 값이 아님.

---

# 14. `locals.tf`

> **이 단계의 작업 정보**
> - **작업 종류:** 새 파일 생성 후 내용 작성
> - **작업 위치:** `ICT_Final_Project\terraform\locals.tf`
> - **사용 도구:** PyCharm / IntelliJ / VS Code / 메모장 등 텍스트 편집기
> - **대상 계정/환경:** 로컬 Terraform 프로젝트
> - **직접 실행하는 파일인가?:** 아니오. 이 파일은 Terraform CLI가 나중에 읽는 설정 파일임.
> - **왜 이 위치/도구를 쓰나?:** 여러 곳에서 재사용할 계산된 문자열과 자동 생성 비밀번호/랜덤 suffix를 정의하는 파일임.

### 잠깐 이해하기 — `locals`와 `random_*`

`variable`은 사용자가 넣거나 바꿀 수 있는 입력값에 가깝고,

`locals`는 Terraform 내부에서 계산한 값을 이름 붙여 재사용하는 데 사용함.

예:

```text
test_subdomain = tf
parent_domain  = example.com
```

를 합쳐:

```text
tf.example.com
```

를 `local.test_domain`으로 만들어 재사용함.

또 `random_password`, `random_id` Resource를 사용해 DB 비밀번호와 S3 이름 suffix를 코드에 하드코딩하지 않고 생성함.

### 지금 할 일

위 경로에 파일을 새로 만들고, 아래에 나오는 코드 블록 전체를 **그 파일 안에 복붙한 뒤 저장**함.

> 아래 HCL 코드는 터미널 명령어가 아님.


```hcl
locals {
  test_domain = "${var.test_subdomain}.${var.parent_domain}"
  www_domain  = "www.${local.test_domain}"
  auth_domain = "auth.${local.test_domain}"

  common_tags = {
    Project     = "Rentversal"
    Environment = "Terraform-Reproduction"
  }

  s3_bucket_name = "${var.s3_bucket_prefix}-${data.aws_caller_identity.target.account_id}-${random_id.s3_suffix.hex}"
}

resource "random_id" "s3_suffix" {
  byte_length = 3
}

# 테스트용 DB 비밀번호를 코드에 하드코딩하지 않고 생성한다.
# 민감값은 Terraform state에 저장되므로 state 파일을 Git에 올리면 안 된다.
resource "random_password" "mysql_root" {
  length  = 24
  special = false
}

resource "random_password" "passwordless_keystore" {
  length  = 24
  special = false
}
```

S3는 bucket 이름이 전 세계에서 유일해야 하므로 다음 형태로 자동 생성함.

```text
home-rentversal-bucket-tf-<AWS_ACCOUNT_ID>-<랜덤문자>
```

따라서 팀원 계정에서 `BucketAlreadyExists`가 날 가능성을 크게 줄임.

---

# 15. `network.tf`

> **이 단계의 작업 정보**
> - **작업 종류:** 새 파일 생성 후 내용 작성
> - **작업 위치:** `ICT_Final_Project\terraform\network.tf`
> - **사용 도구:** PyCharm / IntelliJ / VS Code / 메모장 등 텍스트 편집기
> - **대상 계정/환경:** 로컬 Terraform 프로젝트
> - **직접 실행하는 파일인가?:** 아니오. 이 파일은 Terraform CLI가 나중에 읽는 설정 파일임.
> - **왜 이 위치/도구를 쓰나?:** VPC, 두 Public Subnet, Internet Gateway, Route Table과 연결 관계를 정의하는 파일임.

### 잠깐 이해하기 — `resource`가 뭔가?

Terraform에서:

```hcl
resource "aws_vpc" "home" {
```

라고 쓰면 실제 AWS에 **새로 만들고 Terraform이 관리할 리소스**를 뜻함.

분해하면:

```text
resource
→ 실제 리소스를 생성/관리한다

aws_vpc
→ AWS VPC라는 종류의 리소스다

home
→ Terraform 코드 안에서 이 VPC를 부를 별명이다
```

그래서 뒤에서:

```hcl
aws_vpc.home.id
```

라고 쓰면:

```text
Terraform이 만든 aws_vpc.home의 실제 AWS VPC ID
```

를 의미함.

### 잠깐 이해하기 — Resource끼리 연결되는 방법

예를 들어 Subnet 코드가:

```hcl
vpc_id = aws_vpc.home.id
```

를 참조하면 Terraform은:

```text
VPC를 먼저 생성
→ 실제 VPC ID 확보
→ 그 ID를 사용해 Subnet 생성
```

순서를 자동으로 계산함.

### 지금 할 일

위 경로에 파일을 새로 만들고, 아래에 나오는 코드 블록 전체를 **그 파일 안에 복붙한 뒤 저장**함.

> 아래 HCL 코드는 터미널 명령어가 아님.


```hcl
resource "aws_vpc" "home" {
  cidr_block           = "10.250.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = merge(local.common_tags, {
    Name = "HOME-VPC"
  })
}

resource "aws_internet_gateway" "home" {
  vpc_id = aws_vpc.home.id

  tags = merge(local.common_tags, {
    Name = "HOME-IGW"
  })
}

resource "aws_subnet" "public_2a" {
  vpc_id                  = aws_vpc.home.id
  cidr_block              = "10.250.1.0/24"
  availability_zone       = "ap-northeast-2a"
  map_public_ip_on_launch = true

  tags = merge(local.common_tags, {
    Name = "HOME-PUBLIC-SBN-2A"
  })
}

resource "aws_subnet" "public_2c" {
  vpc_id                  = aws_vpc.home.id
  cidr_block              = "10.250.2.0/24"
  availability_zone       = "ap-northeast-2c"
  map_public_ip_on_launch = true

  tags = merge(local.common_tags, {
    Name = "HOME-PUBLIC-SBN-2C"
  })
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.home.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.home.id
  }

  tags = merge(local.common_tags, {
    Name = "HOME-PUBLIC-RT"
  })
}

resource "aws_route_table_association" "public_2a" {
  subnet_id      = aws_subnet.public_2a.id
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table_association" "public_2c" {
  subnet_id      = aws_subnet.public_2c.id
  route_table_id = aws_route_table.public.id
}
```

이 파일이 현재 프로젝트의 다음 구조를 그대로 만듦.

```text
HOME-VPC 10.250.0.0/16
├─ HOME-PUBLIC-SBN-2A 10.250.1.0/24 / 2a
└─ HOME-PUBLIC-SBN-2C 10.250.2.0/24 / 2c

HOME-PUBLIC-RT
0.0.0.0/0 -> IGW
```

---

# 16. `security.tf`

> **이 단계의 작업 정보**
> - **작업 종류:** 새 파일 생성 후 내용 작성
> - **작업 위치:** `ICT_Final_Project\terraform\security.tf`
> - **사용 도구:** PyCharm / IntelliJ / VS Code / 메모장 등 텍스트 편집기
> - **대상 계정/환경:** 로컬 Terraform 프로젝트
> - **직접 실행하는 파일인가?:** 아니오. 이 파일은 Terraform CLI가 나중에 읽는 설정 파일임.
> - **왜 이 위치/도구를 쓰나?:** ALB/Main/ML/Passwordless용 Security Group과 Inbound/Outbound 규칙을 정의하는 파일임.

### 잠깐 이해하기 — 이 파일도 실행하는 것이 아님

`security.tf`는 Security Group을 **정의**하는 파일임.

지금 이 파일을 저장해도 AWS Console에는 아직 아무것도 생기지 않음.

실제 생성은 뒤의:

```text
terraform apply
```

단계에서 이루어짐.

### 지금 할 일

위 경로에 파일을 새로 만들고, 아래에 나오는 코드 블록 전체를 **그 파일 안에 복붙한 뒤 저장**함.

> 아래 HCL 코드는 터미널 명령어가 아님.


```hcl
resource "aws_security_group" "alb" {
  name        = "HOME-ALB-SG"
  description = "Security group for internet-facing ALB"
  vpc_id      = aws_vpc.home.id

  ingress {
    description = "HTTP from Internet"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTPS from Internet"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(local.common_tags, { Name = "HOME-ALB-SG" })
}

resource "aws_security_group" "main" {
  name        = "HOME-MAIN-EC2-SG"
  description = "Security group for Main EC2"
  vpc_id      = aws_vpc.home.id

  ingress {
    description     = "Nginx 80 only from ALB"
    from_port       = 80
    to_port         = 80
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }

  # 기존 GitHub Actions appleboy/ssh-action을 수정하지 않고 그대로 쓰기 위한 규칙.
  # GitHub-hosted Runner는 고정 단일 IP가 아니므로 단기 재현 실험에서는 0.0.0.0/0을 기본값으로 둔다.
  ingress {
    description = "SSH for existing GitHub Actions CD - temporary lab rule"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.cicd_ssh_cidr]
  }

  # 9022와 3306은 외부에 열지 않는다.
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(local.common_tags, { Name = "HOME-MAIN-EC2-SG" })
}

resource "aws_security_group" "ml" {
  name        = "ML-SG"
  description = "Security group for ML EC2"
  vpc_id      = aws_vpc.home.id

  ingress {
    description     = "Spring Main EC2 to FastAPI"
    from_port       = 8000
    to_port         = 8000
    protocol        = "tcp"
    security_groups = [aws_security_group.main.id]
  }

  ingress {
    description = "SSH for existing GitHub Actions CD - temporary lab rule"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.cicd_ssh_cidr]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(local.common_tags, { Name = "ML-SG" })
}

resource "aws_security_group" "passwordless" {
  name        = "PASSWORDLESS-SG"
  description = "Security group for Passwordless X1280"
  vpc_id      = aws_vpc.home.id

  ingress {
    description = "SSH troubleshooting from administrator IP"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.admin_cidr]
  }

  # Let's Encrypt HTTP-01 standalone validation / renewal
  ingress {
    description = "Let's Encrypt HTTP challenge"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTPS reserved by Passwordless setup"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "Passwordless admin page"
    from_port   = 8143
    to_port     = 8143
    protocol    = "tcp"
    cidr_blocks = [var.admin_cidr]
  }

  ingress {
    description = "Passwordless Auth server"
    from_port   = 8080
    to_port     = 8080
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "Passwordless REST API - current domain-based reproduction"
    from_port   = 11040
    to_port     = 11040
    protocol    = "tcp"
    cidr_blocks = [var.passwordless_rest_cidr]
  }

  ingress {
    description = "Passwordless User Connection"
    from_port   = 12010
    to_port     = 12010
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "Passwordless Push / WebSocket"
    from_port   = 15010
    to_port     = 15010
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "Passwordless internal HTTPS"
    from_port   = 8443
    to_port     = 8443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(local.common_tags, { Name = "PASSWORDLESS-SG" })
}
```

## 16-1. 왜 SSH 22가 `0.0.0.0/0` 기본값인가

현재 프로젝트의 React/Spring/Python CD가 `appleboy/ssh-action` + GitHub-hosted Runner에서 EC2로 SSH하는 방식임. GitHub-hosted Runner는 항상 같은 단일 공인 IP를 쓰는 구조가 아니므로 **CI/CD YAML을 바꾸지 않고 짧은 실험을 재현하는 목적**에서는 22번을 넓게 열어야 CD 성공 가능성이 높음.

이건 장기 운영 권장값이 아님.

```text
단기 Terraform 실험
→ 허용 가능, 강한 SSH key 사용, 실험 후 destroy

장기 운영
→ GitHub OIDC / SSM / self-hosted runner / 고정 egress 등 별도 설계 권장
```

## 16-2. Passwordless 11040

현재 구조처럼 Spring이 `auth.<domain>:11040`을 호출하는 재현을 우선하므로 테스트 기본값은 넓게 둠. 실서비스에서는 Spring이 같은 VPC의 Passwordless Private IP로 호출하도록 바꾸고 `Main EC2 SG -> Passwordless SG :11040`로 줄이는 것이 더 안전함.

이번 실험의 목적은 **현재 구조 재현**이므로 코드를 임의로 바꾸지 않음.

---

# 17. `keypair.tf`

> **이 단계의 작업 정보**
> - **작업 종류:** 새 파일 생성 후 내용 작성
> - **작업 위치:** `ICT_Final_Project\terraform\keypair.tf`
> - **사용 도구:** PyCharm / IntelliJ / VS Code / 메모장 등 텍스트 편집기
> - **대상 계정/환경:** 로컬 Terraform 프로젝트
> - **직접 실행하는 파일인가?:** 아니오. 이 파일은 Terraform CLI가 나중에 읽는 설정 파일임.
> - **왜 이 위치/도구를 쓰나?:** EC2 SSH 인증에 사용할 RSA Key Pair를 Terraform이 생성하고 로컬 PEM 파일로 저장하도록 정의함.

### 잠깐 이해하기 — 왜 Key Pair도 코드로 만드나?

현재 GitHub Actions CD는 SSH로 EC2에 접속함.

새 target AWS 계정에서 EC2를 새로 만들면 그 EC2에 맞는 SSH Key Pair도 필요함.

이 실습에서는 Terraform이:

```text
RSA Private/Public Key 생성
→ AWS EC2 Key Pair 등록
→ 로컬에 .pem 파일 저장
```

까지 하도록 구성함.

### 지금 할 일

위 경로에 파일을 새로 만들고, 아래에 나오는 코드 블록 전체를 **그 파일 안에 복붙한 뒤 저장**함.

> 아래 HCL 코드는 터미널 명령어가 아님.


```hcl
resource "tls_private_key" "ec2" {
  algorithm = "RSA"
  rsa_bits  = 4096
}

resource "aws_key_pair" "home" {
  key_name   = "home-keypair-terraform"
  public_key = tls_private_key.ec2.public_key_openssh

  tags = local.common_tags
}

# 같은 private key를 Main/ML에 사용하여 현재 CD의 EC2_KEY 하나를 그대로 재사용할 수 있게 한다.
resource "local_sensitive_file" "ec2_private_key" {
  content         = tls_private_key.ec2.private_key_pem
  filename        = "${path.module}/home-keypair-terraform.pem"
  file_permission = "0600"
}
```

Terraform이 새 RSA Key Pair를 만들고 `home-keypair-terraform.pem`으로 저장함.

Main/ML에 같은 키를 사용하므로 현재 실제 CD처럼 `EC2_KEY` 하나를 둘 다 사용할 수 있음.

> 이 private key 내용도 Terraform state에 들어감. 장기 운영용 비밀 관리 방식으로 권장하는 설계가 아니라 **재현 실습용**임.

---

# 18. `compute.tf`

> **이 단계의 작업 정보**
> - **작업 종류:** 새 파일 생성 후 내용 작성
> - **작업 위치:** `ICT_Final_Project\terraform\compute.tf`
> - **사용 도구:** PyCharm / IntelliJ / VS Code / 메모장 등 텍스트 편집기
> - **대상 계정/환경:** 로컬 Terraform 프로젝트
> - **직접 실행하는 파일인가?:** 아니오. 이 파일은 Terraform CLI가 나중에 읽는 설정 파일임.
> - **왜 이 위치/도구를 쓰나?:** Main/ML/Passwordless EC2와 EIP, 각 EC2의 첫 부팅 자동 초기화 Script 연결을 정의함.

### 잠깐 이해하기 — `user_data`가 뭔가?

EC2를 새로 만들었다고 Docker까지 자동으로 설치되는 것은 아님.

AWS EC2에는 **첫 부팅 때 자동으로 실행할 Script**를 전달하는 `user_data` 기능이 있음.

이번 흐름은:

```text
Terraform이 EC2 생성
        ↓
EC2 첫 부팅
        ↓
user_data 실행
        ↓
Docker / swap / MySQL / Passwordless 준비
```

임.

### 잠깐 이해하기 — `templatefile(...)`

실제 Bash Script는 `compute.tf` 안에 수백 줄로 넣지 않고:

```text
terraform/scripts/*.sh.tftpl
```

에 분리함.

`templatefile(...)`은 그 Template 파일을 읽으면서 Terraform 값도 끼워 넣어 최종 `user_data`로 전달함.

### 지금 할 일

위 경로에 파일을 새로 만들고, 아래에 나오는 코드 블록 전체를 **그 파일 안에 복붙한 뒤 저장**함.

> 아래 HCL 코드는 터미널 명령어가 아님.


```hcl
# GitHub Actions SSH 대상 주소를 안정적으로 유지하기 위해 Main/ML에도 EIP를 사용한다.
# Passwordless EIP는 auth DNS A Record의 실제 대상이다.
resource "aws_eip" "main" {
  domain = "vpc"
  tags   = merge(local.common_tags, { Name = "HOME-MAIN-EIP-TF" })
}

resource "aws_eip" "ml" {
  domain = "vpc"
  tags   = merge(local.common_tags, { Name = "HOME-ML-EIP-TF" })
}

resource "aws_eip" "passwordless" {
  domain = "vpc"
  tags   = merge(local.common_tags, { Name = "HOME-PASSWORDLESS-EIP-TF" })
}

resource "aws_instance" "main" {
  ami                         = data.aws_ssm_parameter.ubuntu_2604_ami.value
  instance_type               = var.main_instance_type
  subnet_id                   = aws_subnet.public_2a.id
  private_ip                  = var.main_private_ip
  vpc_security_group_ids      = [aws_security_group.main.id]
  key_name                    = aws_key_pair.home.key_name
  associate_public_ip_address = false
  user_data_replace_on_change = true

  user_data = templatefile("${path.module}/scripts/main-init.sh.tftpl", {
    mysql_database      = var.mysql_database
    mysql_root_password = YOUR_DB_ROOT_PASSWORD
  })

  metadata_options {
    http_tokens = "required"
  }

  root_block_device {
    volume_size           = 16
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }

  tags = merge(local.common_tags, { Name = "Main EC2" })
}

resource "aws_instance" "ml" {
  ami                         = data.aws_ssm_parameter.ubuntu_2604_ami.value
  instance_type               = var.ml_instance_type
  subnet_id                   = aws_subnet.public_2a.id
  private_ip                  = var.ml_private_ip
  vpc_security_group_ids      = [aws_security_group.ml.id]
  key_name                    = aws_key_pair.home.key_name
  associate_public_ip_address = false
  user_data_replace_on_change = true

  user_data = templatefile("${path.module}/scripts/ml-init.sh.tftpl", {})

  metadata_options {
    http_tokens = "required"
  }

  root_block_device {
    volume_size           = 16
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }

  tags = merge(local.common_tags, { Name = "ML EC2" })
}

resource "aws_instance" "passwordless" {
  ami                         = data.aws_ssm_parameter.ubuntu_2604_ami.value
  instance_type               = var.passwordless_instance_type
  subnet_id                   = aws_subnet.public_2a.id
  private_ip                  = var.passwordless_private_ip
  vpc_security_group_ids      = [aws_security_group.passwordless.id]
  key_name                    = aws_key_pair.home.key_name
  associate_public_ip_address = false
  user_data_replace_on_change = true

  # EIP는 Instance보다 먼저 할당 가능하므로 expected_eip를 bootstrap script에 전달한다.
  # script는 EIP 연결 + auth DNS 전파가 실제로 끝날 때까지 기다린 뒤 Let's Encrypt를 발급한다.
  user_data = templatefile("${path.module}/scripts/passwordless-init.sh.tftpl", {
    auth_domain       = local.auth_domain
    expected_eip      = aws_eip.passwordless.public_ip
    letsencrypt_email = var.letsencrypt_email
    keystore_password = random_password.passwordless_keystore.result
  })

  metadata_options {
    http_tokens = "required"
  }

  root_block_device {
    volume_size           = 16
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }

  tags = merge(local.common_tags, { Name = "Passwordless EC2" })
}

resource "aws_eip_association" "main" {
  allocation_id = aws_eip.main.id
  instance_id   = aws_instance.main.id
}

resource "aws_eip_association" "ml" {
  allocation_id = aws_eip.ml.id
  instance_id   = aws_instance.ml.id
}

resource "aws_eip_association" "passwordless" {
  allocation_id = aws_eip.passwordless.id
  instance_id   = aws_instance.passwordless.id
}
```

여기서 중요한 자동화는 세 가지임.

```text
Main EC2
→ Docker + 3GB swap + MySQL 자동 준비

ML EC2
→ Docker + 3GB swap 자동 준비
→ FastAPI 컨테이너는 기존 Python CI/CD가 이후 배포

Passwordless EC2
→ Docker + 3GB swap + X1280 + SSL 자동 준비
```

Main/ML에 EIP를 하나씩 추가한 이유는 기존 CI/CD가 SSH 대상 IP를 Secret으로 갖고 있기 때문임. 포트폴리오 아키텍처에서 강조할 필요는 없지만 **재현 자동화 관점에서는 안정적인 `EC2_HOST` / `ML_EC2_HOST`를 제공**함.

---

# 19. `dns.tf`

> **이 단계의 작업 정보**
> - **작업 종류:** 새 파일 생성 후 내용 작성
> - **작업 위치:** `ICT_Final_Project\terraform\dns.tf`
> - **사용 도구:** PyCharm / IntelliJ / VS Code / 메모장 등 텍스트 편집기
> - **대상 계정/환경:** 로컬 Terraform 프로젝트
> - **직접 실행하는 파일인가?:** 아니오. 이 파일은 Terraform CLI가 나중에 읽는 설정 파일임.
> - **왜 이 위치/도구를 쓰나?:** source 계정과 target 계정 사이 Route 53 child-zone 위임, ACM 인증서와 DNS 검증, Passwordless auth A Record를 정의함.

### 잠깐 이해하기 — Cross-account Terraform

이번 파일은 두 계정을 동시에 사용함.

```text
source AWS 계정
example.com 부모 Zone
        │
        │ NS 위임
        ▼
target AWS 계정
tf.example.com child Zone
```

Terraform Resource마다 필요하면:

```hcl
provider = aws.source
```

를 지정하여 **source 계정에 만들 리소스**임을 명확히 함.

그 표시가 없으면 기본 Provider인 target 계정에 만들어짐.

### 잠깐 이해하기 — ACM DNS 검증도 코드로 연결 가능

ACM 인증서 요청 후 사람이 CNAME을 복붙하는 대신:

```text
ACM 인증서 요청
→ 검증용 DNS Record 값을 Terraform이 조회
→ Route 53에 자동 생성
→ ACM 검증 완료 대기
```

까지 연결함.

### 지금 할 일

위 경로에 파일을 새로 만들고, 아래에 나오는 코드 블록 전체를 **그 파일 안에 복붙한 뒤 저장**함.

> 아래 HCL 코드는 터미널 명령어가 아님.


```hcl
# ----- Cross-account Route 53 -----
# 원본 계정의 example.com 부모 Hosted Zone을 찾는다.
data "aws_route53_zone" "parent" {
  provider     = aws.source
  name         = var.parent_domain
  private_zone = false
}

# 팀원(target) 계정에 Terraform 재현용 child Hosted Zone을 만든다.
resource "aws_route53_zone" "test" {
  name = local.test_domain

  tags = merge(local.common_tags, { Name = local.test_domain })
}

# 원본(source) 계정의 example.com에 tf.example.com NS 위임을 자동 등록한다.
resource "aws_route53_record" "delegate_test_zone" {
  provider = aws.source
  zone_id  = data.aws_route53_zone.parent.zone_id
  name     = local.test_domain
  type     = "NS"
  ttl      = 300
  records  = aws_route53_zone.test.name_servers
}

# Main ALB용 ACM 인증서. Passwordless :8143 인증서와는 별개다.
resource "aws_acm_certificate" "main" {
  domain_name               = local.test_domain
  validation_method         = "DNS"
  subject_alternative_names = [local.www_domain]

  lifecycle {
    create_before_destroy = true
  }

  tags = local.common_tags
}

resource "aws_route53_record" "acm_validation" {
  for_each = {
    for dvo in aws_acm_certificate.main.domain_validation_options : dvo.domain_name => {
      name   = dvo.resource_record_name
      record = dvo.resource_record_value
      type   = dvo.resource_record_type
    }
  }

  zone_id = aws_route53_zone.test.zone_id
  name    = each.value.name
  type    = each.value.type
  ttl     = 60
  records = [each.value.record]
}

resource "aws_acm_certificate_validation" "main" {
  depends_on = [terraform_data.dns_delegation_ready]

  certificate_arn         = aws_acm_certificate.main.arn
  validation_record_fqdns = [for record in aws_route53_record.acm_validation : record.fqdn]
}

# auth.tf.example.com -> Passwordless EC2 EIP
resource "aws_route53_record" "auth" {
  zone_id = aws_route53_zone.test.zone_id
  name    = local.auth_domain
  type    = "A"
  ttl     = 60
  records = [aws_eip.passwordless.public_ip]
}

# Terraform apply 중 ACM/Passwordless 인증이 시작되기 전에 부모 NS 위임이 존재하도록 명시한다.
# ACM validation 자체는 DNS가 실제로 전파될 때까지 기다린다.
resource "terraform_data" "dns_delegation_ready" {
  depends_on = [aws_route53_record.delegate_test_zone]
}
```

이 파일이 이번 실습의 핵심 중 하나임.

```text
원본 AWS 계정
example.com Hosted Zone
        │
        │ NS delegation (Terraform)
        ▼
팀원 AWS 계정
tf.example.com Hosted Zone
```

그 다음 팀원 계정 안에서 ACM DNS 검증 레코드까지 Terraform이 생성함.

---

# 20. `alb.tf`

> **이 단계의 작업 정보**
> - **작업 종류:** 새 파일 생성 후 내용 작성
> - **작업 위치:** `ICT_Final_Project\terraform\alb.tf`
> - **사용 도구:** PyCharm / IntelliJ / VS Code / 메모장 등 텍스트 편집기
> - **대상 계정/환경:** 로컬 Terraform 프로젝트
> - **직접 실행하는 파일인가?:** 아니오. 이 파일은 Terraform CLI가 나중에 읽는 설정 파일임.
> - **왜 이 위치/도구를 쓰나?:** ALB, Target Group, HTTP/HTTPS Listener와 Route 53 Alias Record를 정의하는 파일임.

### 이 파일에서 만들어지는 요청 흐름

```text
사용자
→ HTTP :80이면 HTTPS로 Redirect
→ HTTPS :443
→ ACM 인증서
→ ALB
→ Target Group :80
→ Main EC2 :80
```

`tf.example.com`와 `www.tf.example.com`도 이 파일에서 ALB에 Alias로 연결함.

### 지금 할 일

위 경로에 파일을 새로 만들고, 아래에 나오는 코드 블록 전체를 **그 파일 안에 복붙한 뒤 저장**함.

> 아래 HCL 코드는 터미널 명령어가 아님.


```hcl
resource "aws_lb" "home" {
  name               = "HOME-ALB"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.alb.id]
  subnets = [
    aws_subnet.public_2a.id,
    aws_subnet.public_2c.id
  ]

  tags = merge(local.common_tags, { Name = "HOME-ALB" })
}

resource "aws_lb_target_group" "home" {
  name     = "HOME-ALB-TG"
  port     = 80
  protocol = "HTTP"
  vpc_id   = aws_vpc.home.id

  health_check {
    enabled             = true
    path                = "/"
    protocol            = "HTTP"
    matcher             = "200-399"
    healthy_threshold   = 2
    unhealthy_threshold = 3
    interval            = 30
    timeout             = 5
  }

  tags = local.common_tags
}

resource "aws_lb_target_group_attachment" "main" {
  target_group_arn = aws_lb_target_group.home.arn
  target_id        = aws_instance.main.id
  port             = 80
}

resource "aws_lb_listener" "http" {
  load_balancer_arn = aws_lb.home.arn
  port              = 80
  protocol          = "HTTP"

  default_action {
    type = "redirect"

    redirect {
      port        = "443"
      protocol    = "HTTPS"
      status_code = "HTTP_301"
    }
  }
}

resource "aws_lb_listener" "https" {
  load_balancer_arn = aws_lb.home.arn
  port              = 443
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-TLS13-1-2-2021-06"
  certificate_arn   = aws_acm_certificate_validation.main.certificate_arn

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.home.arn
  }
}

# tf.example.com -> ALB
resource "aws_route53_record" "root" {
  zone_id = aws_route53_zone.test.zone_id
  name    = local.test_domain
  type    = "A"

  alias {
    name                   = aws_lb.home.dns_name
    zone_id                = aws_lb.home.zone_id
    evaluate_target_health = true
  }
}

# www.tf.example.com -> ALB
resource "aws_route53_record" "www" {
  zone_id = aws_route53_zone.test.zone_id
  name    = local.www_domain
  type    = "A"

  alias {
    name                   = aws_lb.home.dns_name
    zone_id                = aws_lb.home.zone_id
    evaluate_target_health = true
  }
}
```

흐름:

```text
HTTP :80
→ 301 HTTPS :443 Redirect

HTTPS :443
→ ACM Certificate
→ HOME-ALB-TG :80
→ Main EC2 :80
```

**주의:** Terraform 직후에는 React/Nginx 컨테이너가 아직 기존 CI/CD로 배포되기 전이므로 Target Group이 `unhealthy`여도 이상한 것이 아님. React 배포 후 `healthy`가 되어야 함.

---

# 21. `s3.tf`

> **이 단계의 작업 정보**
> - **작업 종류:** 새 파일 생성 후 내용 작성
> - **작업 위치:** `ICT_Final_Project\terraform\s3.tf`
> - **사용 도구:** PyCharm / IntelliJ / VS Code / 메모장 등 텍스트 편집기
> - **대상 계정/환경:** 로컬 Terraform 프로젝트
> - **직접 실행하는 파일인가?:** 아니오. 이 파일은 Terraform CLI가 나중에 읽는 설정 파일임.
> - **왜 이 위치/도구를 쓰나?:** 새 S3 Bucket과 업로드 전용 IAM User/Access Key를 정의하는 파일임.

### 잠깐 이해하기 — S3 Bucket 이름이 왜 자동으로 달라지나?

S3 Bucket 이름은 AWS 계정 안에서만 유일하면 되는 것이 아니라 **전 세계 S3 전체에서 유일해야 함.**

따라서 기존 운영 Bucket 이름을 그대로 쓰다가 충돌하지 않도록:

```text
prefix + AWS Account ID + random suffix
```

형태로 새 이름을 자동 생성함.

Bucket 자체는 Terraform이 만들지만 기존 Object 데이터는 자동 복제하지 않으며, 필요하면 뒤의 선택적 S3 이전 장을 사용함.

### 지금 할 일

위 경로에 파일을 새로 만들고, 아래에 나오는 코드 블록 전체를 **그 파일 안에 복붙한 뒤 저장**함.

> 아래 HCL 코드는 터미널 명령어가 아님.


```hcl
resource "aws_s3_bucket" "uploads" {
  bucket        = local.s3_bucket_name
  force_destroy = true

  tags = merge(local.common_tags, { Name = local.s3_bucket_name })
}

resource "aws_s3_bucket_ownership_controls" "uploads" {
  bucket = aws_s3_bucket.uploads.id

  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

# 기존 프로젝트의 "객체 공개 읽기" 구조를 재현한다.
resource "aws_s3_bucket_public_access_block" "uploads" {
  bucket = aws_s3_bucket.uploads.id

  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}

resource "aws_s3_bucket_server_side_encryption_configuration" "uploads" {
  bucket = aws_s3_bucket.uploads.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_policy" "public_read" {
  bucket = aws_s3_bucket.uploads.id

  depends_on = [aws_s3_bucket_public_access_block.uploads]

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "PublicReadGetObject"
        Effect    = "Allow"
        Principal = "*"
        Action    = "s3:GetObject"
        Resource  = "${aws_s3_bucket.uploads.arn}/*"
      }
    ]
  })
}

# 현재 Spring CD가 S3_ACCESS_KEY / S3_SECRET_KEY를 주입하므로
# Terraform 재현 환경도 동일한 방식의 전용 IAM 사용자를 만든다.
resource "aws_iam_user" "s3_uploader" {
  name = "project-s3-uploader-tf"
  tags = local.common_tags
}

resource "aws_iam_user_policy" "s3_uploader" {
  name = "project-s3-policy-tf"
  user = aws_iam_user.s3_uploader.name

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "ObjectAccess"
        Effect   = "Allow"
        Action   = ["s3:PutObject", "s3:DeleteObject", "s3:GetObject"]
        Resource = "${aws_s3_bucket.uploads.arn}/*"
      },
      {
        Sid      = "ListBucket"
        Effect   = "Allow"
        Action   = ["s3:ListBucket"]
        Resource = aws_s3_bucket.uploads.arn
      }
    ]
  })
}

resource "aws_iam_access_key" "s3_uploader" {
  user = aws_iam_user.s3_uploader.name
}
```

현재 프로젝트에서 사용한 것과 같은 성격으로:

```text
Bucket Object 공개 GetObject
백엔드 전용 IAM User
PutObject / DeleteObject / GetObject
```

를 구성함.

## 21-1. 팀원 계정의 S3 Account-level Block Public Access가 켜져 있는 경우

Bucket-level 설정을 Terraform에서 해제해도 **계정 전체 수준의 Block Public Access**가 public policy를 막을 수 있음.

이 경우 무조건 계정 전체 보안 설정을 코드에서 끄지 말고 먼저 팀원에게 확인함. 이 계정이 Terraform 실험 전용이라서 계정 수준 차단도 내려도 된다고 합의된 경우에만 별도 Terraform resource로 관리할 수 있음.

실서비스 계정 전체에 영향을 주는 설정이므로 이 가이드의 기본 코드에는 일부러 넣지 않았음.

---

# 22. `outputs.tf`

> **이 단계의 작업 정보**
> - **작업 종류:** 새 파일 생성 후 내용 작성
> - **작업 위치:** `ICT_Final_Project\terraform\outputs.tf`
> - **사용 도구:** PyCharm / IntelliJ / VS Code / 메모장 등 텍스트 편집기
> - **대상 계정/환경:** 로컬 Terraform 프로젝트
> - **직접 실행하는 파일인가?:** 아니오. 이 파일은 Terraform CLI가 나중에 읽는 설정 파일임.
> - **왜 이 위치/도구를 쓰나?:** Terraform 적용 후 사람이 알아야 하는 IP, URL, Bucket 이름, Secret용 값들을 출력하도록 정의하는 파일임.

### 잠깐 이해하기 — `output`이 뭔가?

AWS 리소스는 생성된 뒤에야 실제 값이 정해지는 것이 많음.

예:

```text
EIP
ALB DNS Name
S3 Bucket Name
IAM Access Key
```

그래서 Terraform이 끝난 뒤:

```text
terraform output -raw main_ec2_public_ip
```

처럼 필요한 값을 꺼낼 수 있도록 `output`을 정의함.

이 값들을 나중에 GitHub Secrets에 넣게 됨.

### 지금 할 일

위 경로에 파일을 새로 만들고, 아래에 나오는 코드 블록 전체를 **그 파일 안에 복붙한 뒤 저장**함.

> 아래 HCL 코드는 터미널 명령어가 아님.


```hcl
output "service_url" {
  value = "https://${local.test_domain}"
}

output "www_service_url" {
  value = "https://${local.www_domain}"
}

output "passwordless_admin_url" {
  value = "https://${local.auth_domain}:8143"
}

output "passwordless_auth_server_url" {
  value = "http://${local.auth_domain}:11040"
}

output "alb_dns_name" {
  value = aws_lb.home.dns_name
}

output "main_ec2_public_ip" {
  value = aws_eip.main.public_ip
}

output "ml_ec2_public_ip" {
  value = aws_eip.ml.public_ip
}

output "ml_ec2_private_ip" {
  value = aws_instance.ml.private_ip
}

output "passwordless_eip" {
  value = aws_eip.passwordless.public_ip
}

output "ec2_private_key_file" {
  value = local_sensitive_file.ec2_private_key.filename
}

output "db_url" {
  value = "jdbc:mysql://localhost:3306/${var.mysql_database}?serverTimezone=Asia/Seoul&characterEncoding=UTF-8&useUnicode=true"
}

output "db_username" {
  value = "root"
}

output "db_password" {
  value     = random_password.mysql_root.result
  sensitive = true
}

output "s3_bucket" {
  value = aws_s3_bucket.uploads.bucket
}

output "s3_region" {
  value = var.aws_region
}

output "s3_access_key" {
  value     = aws_iam_access_key.s3_uploader.id
  sensitive = true
}

output "s3_secret_key" {
  value     = aws_iam_access_key.s3_uploader.secret
  sensitive = true
}

output "target_child_zone_name_servers" {
  value = aws_route53_zone.test.name_servers
}

output "github_secrets_summary" {
  value = <<-EOT
  EC2_HOST=${aws_eip.main.public_ip}
  ML_EC2_HOST=${aws_eip.ml.public_ip}
  ML_EC2_PRIVATE_IP=${aws_instance.ml.private_ip}
  DB_URL=jdbc:mysql://localhost:3306/${var.mysql_database}?serverTimezone=Asia/Seoul&characterEncoding=UTF-8&useUnicode=true
  DB_USERNAME=root
  S3_BUCKET=${aws_s3_bucket.uploads.bucket}
  S3_REGION=${var.aws_region}
  PASSWORDLESS_AUTH_SERVER_URL=http://${local.auth_domain}:11040
  EOT
}
```

`terraform apply` 후 GitHub Secrets로 옮겨야 할 값을 여기서 얻음.

---

# 23. Main EC2 자동 초기화 스크립트

> **이 단계의 작업 정보**
> - **작업 종류:** 새 Template 파일 생성 후 Bash Script 작성
> - **작업 위치:** `ICT_Final_Project\terraform\scripts\main-init.sh.tftpl`
> - **사용 도구:** 텍스트 편집기
> - **대상 계정/환경:** 새로 생성될 Ubuntu EC2
> - **직접 실행하는 파일인가?:** 내 PC에서는 직접 실행하지 않음. Terraform이 EC2 `user_data`로 전달함.
> - **왜 이 위치/도구를 쓰나?:** Main EC2가 처음 부팅될 때 실행할 Linux Bash Script Template임. Docker, 3GB swap, MySQL 컨테이너를 자동 준비함.

### 잠깐 이해하기 — 이 Script를 내 Windows에서 실행하는 것이 아님

확장자는 `.sh.tftpl`임.

```text
내 Windows PC에서 직접 실행
X

Terraform이 Template 읽음
→ EC2 user_data로 전달
→ 새 Ubuntu EC2가 첫 부팅하면서 실행
O
```

즉 아래 Bash 명령을 CMD나 PowerShell에 붙여넣으면 안 됨.

### 지금 할 일

위 경로에 파일을 만들고 아래 Bash 코드 전체를 **파일 내용으로 저장**함.


파일:

```text
terraform/scripts/main-init.sh.tftpl
```

```bash
#!/usr/bin/env bash
set -euo pipefail

MYSQL_DATABASE="${mysql_database}"
MYSQL_ROOT_PASSWORD="${mysql_root_password}"

export DEBIAN_FRONTEND=noninteractive

# 작은 EC2의 메모리 부족 완화: 기존 프로젝트에서 사용한 3GB swap 패턴 자동화
swapoff /swapfile 2>/dev/null || true
rm -f /swapfile
fallocate -l 3G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
grep -q '^/swapfile ' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab

# Docker 공식 저장소 설치
apt-get update
apt-get install -y ca-certificates curl gnupg
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" > /etc/apt/sources.list.d/docker.list
apt-get update
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
systemctl enable --now docker
usermod -aG docker ubuntu

# 기존 프로젝트 방식의 MySQL 8.0 컨테이너를 자동 생성한다.
docker volume create mysql-data >/dev/null

docker rm -f mysql-db 2>/dev/null || true
docker run -d \
  --name mysql-db \
  -e MYSQL_ROOT_PASSWORD="$MYSQL_ROOT_PASSWORD" \
  -e MYSQL_ROOT_HOST="%" \
  -e MYSQL_DATABASE="$MYSQL_DATABASE" \
  -p 127.0.0.1:3306:3306 \
  -v mysql-data:/var/lib/mysql \
  --restart unless-stopped \
  mysql:8.0

# MySQL이 실제 요청을 받을 준비가 될 때까지 기다린다.
for i in $(seq 1 60); do
  if docker exec mysql-db mysqladmin ping -uroot -p"$MYSQL_ROOT_PASSWORD" --silent >/dev/null 2>&1; then
    echo "MySQL is ready"
    exit 0
  fi
  sleep 5
done

echo "MySQL did not become ready in time" >&2
exit 1
```

기존 실습에서 사람이 하던:

```text
swap 생성
Docker 설치
mysql:8.0 pull
mysql-db run
```

을 EC2 첫 부팅에서 자동으로 수행함.

3306은 `127.0.0.1`에만 bind하므로 인터넷에서 직접 MySQL에 접근하지 않음. Spring 컨테이너는 현재처럼 `--network host`를 쓰므로 `localhost:3306`으로 연결 가능함.

---

# 24. ML EC2 자동 초기화 스크립트

> **이 단계의 작업 정보**
> - **작업 종류:** 새 Template 파일 생성 후 Bash Script 작성
> - **작업 위치:** `ICT_Final_Project\terraform\scripts\ml-init.sh.tftpl`
> - **사용 도구:** 텍스트 편집기
> - **대상 계정/환경:** 새로 생성될 Ubuntu EC2
> - **직접 실행하는 파일인가?:** 내 PC에서는 직접 실행하지 않음. Terraform이 EC2 `user_data`로 전달함.
> - **왜 이 위치/도구를 쓰나?:** ML EC2 첫 부팅 때 Docker와 3GB swap을 자동 준비하는 Bash Script Template임. FastAPI 컨테이너 자체는 기존 Python CI/CD가 배포함.

### 이 Script의 자동화 경계

```text
Terraform user_data
→ Docker 설치까지

기존 Python GitHub Actions CD
→ FastAPI Docker Image pull/run
```

따라서 Terraform 때문에 기존 Python CD를 수정하지 않음.

### 지금 할 일

위 경로에 파일을 만들고 아래 Bash 코드 전체를 **파일 내용으로 저장**함.


파일:

```text
terraform/scripts/ml-init.sh.tftpl
```

```bash
#!/usr/bin/env bash
set -euo pipefail

export DEBIAN_FRONTEND=noninteractive

swapoff /swapfile 2>/dev/null || true
rm -f /swapfile
fallocate -l 3G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
grep -q '^/swapfile ' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab

apt-get update
apt-get install -y ca-certificates curl gnupg
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" > /etc/apt/sources.list.d/docker.list
apt-get update
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
systemctl enable --now docker
usermod -aG docker ubuntu

docker --version
```

여기서는 FastAPI 이미지를 미리 실행하지 않음.

이유:

```text
Terraform
→ Docker를 받을 수 있는 서버 준비

기존 GitHub Actions Python CI/CD
→ 실제 FastAPI Docker Image 배포
```

로 책임을 분리하여 **기존 CI/CD를 변경하지 않기 위해서임**.

---

# 25. Passwordless EC2 자동 초기화 스크립트

> **이 단계의 작업 정보**
> - **작업 종류:** 새 Template 파일 생성 후 Bash Script 작성
> - **작업 위치:** `ICT_Final_Project\terraform\scripts\passwordless-init.sh.tftpl`
> - **사용 도구:** 텍스트 편집기
> - **대상 계정/환경:** 새로 생성될 Ubuntu EC2
> - **직접 실행하는 파일인가?:** 내 PC에서는 직접 실행하지 않음. Terraform이 EC2 `user_data`로 전달함.
> - **왜 이 위치/도구를 쓰나?:** Passwordless EC2 첫 부팅 때 Docker, swap, Let's Encrypt, keystore, X1280 Container를 자동 구성하는 Bash Script Template임.

### 이 Script에서 자동화하는 것

중간 프로젝트에서 MobaXterm으로 수동 실행했던 서버 작업 중 AWS/Ubuntu에서 자동화 가능한 부분을 옮긴 것임.

```text
Docker 설치
EIP/DNS 준비 대기
Let's Encrypt 인증서 발급
PKCS12/keystore 생성
Passwordless X1280 실행
certbot 갱신 hook 설정
```

다만 Passwordless Members 사이트에서 하는 `setting.ap`, Server ID/Key 발급은 외부 서비스 웹 절차이므로 뒤에서 별도 수동 단계로 진행함.

### 지금 할 일

위 경로에 파일을 만들고 아래 Bash 코드 전체를 **파일 내용으로 저장**함.


파일:

```text
terraform/scripts/passwordless-init.sh.tftpl
```

```bash
#!/usr/bin/env bash
set -euo pipefail

DOMAIN="${auth_domain}"
EXPECTED_EIP="${expected_eip}"
LE_EMAIL="${letsencrypt_email}"
KEYSTORE_PASS="${keystore_password}"

export DEBIAN_FRONTEND=noninteractive

# swap 3GB
swapoff /swapfile 2>/dev/null || true
rm -f /swapfile
fallocate -l 3G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
grep -q '^/swapfile ' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab

# Docker + Passwordless SSL 자동화에 필요한 도구
apt-get update
apt-get install -y ca-certificates curl gnupg certbot default-jdk openssl
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" > /etc/apt/sources.list.d/docker.list
apt-get update
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
systemctl enable --now docker
usermod -aG docker ubuntu

# EC2 생성과 동시에 user_data가 시작되므로 EIP 연결/Route53 위임/기록 전파가 끝날 때까지 기다린다.
# IMDSv2에서 현재 Public IPv4를 읽고, DNS도 같은 EIP를 가리키는지 확인한다.
READY=0
for i in $(seq 1 180); do
  TOKEN=$(curl -fsS -X PUT -H "X-aws-ec2-metadata-token-ttl-seconds: 60" http://169.254.169.254/latest/api/token 2>/dev/null || true)
  CURRENT_PUBLIC_IP=""
  if [ -n "$TOKEN" ]; then
    CURRENT_PUBLIC_IP=$(curl -fsS -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/public-ipv4 2>/dev/null || true)
  fi
  DNS_IP=$(getent ahostsv4 "$DOMAIN" 2>/dev/null | awk 'NR==1 {print $1}' || true)

  if [ "$CURRENT_PUBLIC_IP" = "$EXPECTED_EIP" ] && [ "$DNS_IP" = "$EXPECTED_EIP" ]; then
    READY=1
    break
  fi

  echo "Waiting for EIP/DNS: current=$CURRENT_PUBLIC_IP dns=$DNS_IP expected=$EXPECTED_EIP"
  sleep 10
done

if [ "$READY" != "1" ]; then
  echo "EIP/DNS was not ready within 30 minutes" >&2
  exit 1
fi

# 중간 프로젝트에서 수동으로 수행했던 Let's Encrypt 과정을 비대화형으로 자동화한다.
# Main ALB용 ACM 인증서와 별개이며, 이 인증서는 auth 도메인의 X1280 :8143용이다.
certbot certonly \
  --standalone \
  --non-interactive \
  --agree-tos \
  --no-eff-email \
  --email "$LE_EMAIL" \
  -d "$DOMAIN"

mkdir -p /home/ssl
chmod 700 /home/ssl
cp "/etc/letsencrypt/live/$DOMAIN/fullchain.pem" /home/ssl/cert.pem
cp "/etc/letsencrypt/live/$DOMAIN/privkey.pem" /home/ssl/privkey.pem

openssl pkcs12 -export \
  -in /home/ssl/cert.pem \
  -inkey /home/ssl/privkey.pem \
  -out /home/ssl/tomcat.p12 \
  -name tomcat \
  -passout pass:"$KEYSTORE_PASS"

rm -f /home/ssl/tomcat.keystore
keytool -importkeystore \
  -noprompt \
  -deststorepass "$KEYSTORE_PASS" \
  -destkeystore /home/ssl/tomcat.keystore \
  -srckeystore /home/ssl/tomcat.p12 \
  -srcstoretype PKCS12 \
  -srcstorepass "$KEYSTORE_PASS"

chmod 600 /home/ssl/privkey.pem /home/ssl/tomcat.keystore /home/ssl/tomcat.p12
chmod 644 /home/ssl/cert.pem

docker network inspect some-network >/dev/null 2>&1 || docker network create some-network

docker rm -f server 2>/dev/null || true

docker run -d --name server \
  --network some-network \
  --restart always \
  --cpus=1 \
  --cpuset-cpus="0" \
  --cpu-shares=1024 \
  --memory=1g \
  --memory-swap=2g \
  -e DOMAIN="$DOMAIN" \
  -e AUTH_KEYSTORE_FILE_PATH=/etc/opt/x1280/ssl/tomcat.keystore \
  -e AUTH_KEYSTORE_PASS="$KEYSTORE_PASS" \
  -e SSL_CERT_PATH=/etc/opt/x1280/ssl/cert.pem \
  -e SSL_CERT_KEY_PATH=/etc/opt/x1280/ssl/privkey.pem \
  -v auth-settings:/opt/x1280/tomcat/conf/passwordless \
  -v auth-logs:/opt/x1280/tomcat/logs \
  -v user-connection-logs:/opt/x1280/connector/logs \
  -v push-request-logs:/opt/x1280/pushConnector/logs \
  -v config:/etc/opt/x1280 \
  -v database:/var/lib/mysql \
  -v /home/ssl:/etc/opt/x1280/ssl:ro \
  -p 8006:8005 \
  -p 8080:8080 \
  -p 8180:8180 \
  -p 8143:8143 \
  -p 8443:8443 \
  -p 11040:11040 \
  -p 12010:12010 \
  -p 15010:15010 \
  dualauth/passwordless-x1280-single:latest

# certbot 자동 갱신 후 X1280용 keystore도 다시 만들고 컨테이너를 재시작하도록 deploy hook을 둔다.
cat > /etc/letsencrypt/renewal-hooks/deploy/passwordless-x1280.sh <<EOF
#!/usr/bin/env bash
set -euo pipefail
DOMAIN="$DOMAIN"
KEYSTORE_PASS="$KEYSTORE_PASS"
cp "/etc/letsencrypt/live/\$DOMAIN/fullchain.pem" /home/ssl/cert.pem
cp "/etc/letsencrypt/live/\$DOMAIN/privkey.pem" /home/ssl/privkey.pem
openssl pkcs12 -export -in /home/ssl/cert.pem -inkey /home/ssl/privkey.pem -out /home/ssl/tomcat.p12 -name tomcat -passout pass:"\$KEYSTORE_PASS"
rm -f /home/ssl/tomcat.keystore
keytool -importkeystore -noprompt -deststorepass "\$KEYSTORE_PASS" -destkeystore /home/ssl/tomcat.keystore -srckeystore /home/ssl/tomcat.p12 -srcstoretype PKCS12 -srcstorepass "\$KEYSTORE_PASS"
chmod 600 /home/ssl/privkey.pem /home/ssl/tomcat.keystore /home/ssl/tomcat.p12
chmod 644 /home/ssl/cert.pem
docker restart server
EOF
chmod 700 /etc/letsencrypt/renewal-hooks/deploy/passwordless-x1280.sh
systemctl enable --now certbot.timer 2>/dev/null || true
```

## 25-1. 중간 프로젝트 방식과 달라진 점

중간 프로젝트에서는:

```text
EC2 접속
→ Docker 설치
→ X1280 USE_SSL=false 실행
→ certbot 수동 실행
→ openssl / keytool 수동 실행
→ 인증서 docker cp
→ X1280 삭제 후 SSL 옵션으로 재실행
```

했음.

Terraform 버전은 사람이 할 이유가 없는 중간 작업을 줄여서:

```text
EC2 생성
→ Docker 설치
→ EIP + DNS가 준비될 때까지 자동 대기
→ certbot 비대화형 발급
→ keystore 자동 생성
→ 처음부터 SSL 옵션으로 X1280 실행
```

하도록 함.

결과적으로 사용하는 X1280 이미지, 포트, Docker volume, SSL 환경변수 구조는 중간 프로젝트 가이드의 것을 유지함.

## 25-2. SSL 자동 갱신

원래 certbot 인증서 파일만 자동 갱신되어도 X1280용 `tomcat.keystore`가 자동으로 갱신되는 것은 아님.

그래서 이 스크립트는 certbot deploy hook도 만들고:

```text
인증서 갱신
→ PKCS12 재생성
→ tomcat.keystore 재생성
→ X1280 restart
```

까지 이어지게 함.

---

# 26. `terraform.tfvars.example`

> **이 단계의 작업 정보**
> - **작업 종류:** 예시 변수 파일 생성 + 실제 변수 파일 복사
> - **작업 위치:** `ICT_Final_Project\terraform`
> - **사용 도구:** 텍스트 편집기 + 필요하면 터미널/파일 탐색기
> - **대상 계정/환경:** 로컬 Terraform 프로젝트
> - **직접 실행하는 파일인가?:** `terraform.tfvars.example`은 실행 파일이 아님.
> - **왜 이 위치/도구를 쓰나?:** `variables.tf`에는 변수의 종류와 기본값을 정의했고, 이 단계에서는 이 PC/실험에서 실제 사용할 값들을 별도 파일로 준비하기 때문임.

### 잠깐 이해하기 — `variables.tf`와 `terraform.tfvars` 차이

쉽게 보면:

```text
variables.tf
→ "이런 입력값을 사용할 거야"라고 변수의 틀을 정의

terraform.tfvars
→ "이번 실행에서는 실제로 이 값을 쓸 거야"라고 값 입력
```

예:

```text
variables.tf
admin_cidr라는 값이 필요함

terraform.tfvars
admin_cidr = "203.0.113.10/32"
```

`terraform.tfvars.example`은 Git에 올려도 되는 **양식 샘플**이고,
실제 개인 IP/이메일 등이 들어간 `terraform.tfvars`는 Git에 올리지 않음.

### 복사 방법

세 방법 중 편한 것 하나만 사용.

**파일 탐색기**

```text
terraform.tfvars.example 복사
→ 같은 폴더에 붙여넣기
→ 복사본 이름을 terraform.tfvars 로 변경
```

**CMD**

```text
copy terraform.tfvars.example terraform.tfvars
```

**PowerShell**

```text
Copy-Item terraform.tfvars.example terraform.tfvars
```

이 명령은 반드시 `ICT_Final_Project\terraform`에서 실행하는 것이 가장 단순함. 다른 폴더에서 실행하려면 전체 경로를 적어야 하기 때문임.


```hcl
# 이 파일을 terraform.tfvars 로 복사한 뒤 값만 바꾼다.
source_aws_profile = "rentversal-source"
target_aws_profile = "rentversal-target"

parent_domain  = "example.com"
test_subdomain = "tf"

# CMD에서 `curl https://checkip.amazonaws.com` 실행 후 나온 IP 뒤에 /32를 붙인다.
admin_cidr = "YOUR.PUBLIC.IP/32"

# 기존 GitHub-hosted Actions SSH CD를 수정하지 않는 단기 실험용.
# 보안상 장기 운영에는 사용하지 말고 테스트 후 terraform destroy 한다.
cicd_ssh_cidr = "0.0.0.0/0"

# 기존 구조처럼 Spring이 auth 도메인:11040을 호출하도록 재현하는 단기 테스트 값.
passwordless_rest_cidr = "0.0.0.0/0"

letsencrypt_email = "YOUR_EMAIL"

main_instance_type         = "t3.micro"
ml_instance_type           = "t3.micro"
passwordless_instance_type = "t3.small"

# Terraform 실험용으로 고정한 Private IP. 운영 계정의 실제 IP라는 뜻은 아니다.
main_private_ip         = "10.250.1.10"
ml_private_ip           = "10.250.1.20"
passwordless_private_ip = "10.250.1.30"

mysql_database   = "rentversal"
s3_bucket_prefix = "home-rentversal-bucket-tf"
```

이제 복사해서 실제 파일을 만듦.

터미널 예시(CMD):

```cmd
copy terraform.tfvars.example terraform.tfvars
```

`terraform.tfvars`에서 최소한 다음 두 값은 반드시 실제 값으로 바꿈.

```hcl
admin_cidr       = "내공인IP/32"
letsencrypt_email = "내 이메일"
```

그리고 source/target profile 이름을 다르게 만들었다면 해당 이름도 바꿈.

---

# 27. Terraform 초기화 전 Profile 마지막 검증

> **이 단계의 작업 정보**
> - **작업 종류:** 터미널 명령어 실행
> - **작업 위치:** `ICT_Final_Project\terraform` 권장
> - **사용 도구:** 어떤 터미널이든 가능
> - **대상 계정/환경:** source / target AWS 계정
> - **왜 이 위치/도구를 쓰나?:** AWS CLI 자체는 위치 무관하지만 이제부터 곧바로 Terraform 명령을 실행할 것이므로 `terraform` 폴더로 이동해 둔 상태에서 연속 진행하는 것이 가장 덜 헷갈림.

### 먼저 현재 위치 확인

터미널 예시(CMD):

```text
cd
```

PowerShell:

```text
Get-Location
```

예상 형태:

```text
D:\ICT_Final_Project\terraform
```

다른 폴더라면 본인의 실제 프로젝트 경로로 이동함.

```text
cd D:\ICT_Final_Project\terraform
```

이후 이 장부터 `terraform destroy` 전까지 대부분의 `terraform ...` 명령은 **이 폴더에서 실행**함.


`terraform/` 폴더에서:

```cmd
aws sts get-caller-identity --profile rentversal-source
aws sts get-caller-identity --profile rentversal-target
```

그리고 원본 계정에서 Hosted Zone을 찾을 수 있는지:

```cmd
aws route53 list-hosted-zones-by-name --dns-name example.com --profile rentversal-source
```

`example.com`가 보여야 함.

---

# 28. Terraform 실행

## 28-0. 먼저 이해하기 — Terraform 실행 순서

지금까지 한 일은 전부:

```text
"이런 AWS 인프라를 만들겠다"
```

라고 파일에 정의한 것뿐임.

아직 실제 AWS 리소스를 생성하지 않았음.

이제 처음으로 Terraform CLI가 현재 폴더의 `.tf` 파일을 읽음.

기본 흐름:

```text
terraform fmt
→ 코드 형식 정리

terraform init
→ 현재 폴더를 Terraform 작업 폴더로 초기화
→ 필요한 Provider 다운로드

terraform validate
→ 설정 문법/구조 검증

terraform plan
→ 실제 변경 전 무엇이 생성/수정/삭제될지 미리 보기

terraform apply
→ 실제 AWS에 적용
```

### 중요한 실행 위치

이 장의 모든 명령은:

```text
ICT_Final_Project\terraform
```

에서 실행함.

이유는 Terraform CLI가 **현재 폴더의 `.tf` 파일들을 읽기 때문**임.

### State도 지금부터 생기기 시작함

Terraform은 자신이 만든 리소스를 기억해야 함.

쉽게 말해:

```text
Terraform 코드의 aws_vpc.home
        ↕
실제 AWS의 vpc-xxxxxxxx
```

연결 관계를 기록하는 장부가 **Terraform State**임.

로컬 실습에서는 `terraform.tfstate` 파일이 생성될 수 있음.

민감정보가 포함될 수 있으므로 `.gitignore`에서 Git 제외해 둔 것임.


## 28-1. 포맷

> **이 단계의 작업 정보**
> - **작업 종류:** Terraform CLI 명령
> - **작업 위치:** `ICT_Final_Project\terraform`
> - **사용 도구:** CMD / PowerShell / Windows Terminal / IDE Terminal 모두 가능
> - **대상 계정/환경:** Terraform 설정의 source/target AWS 계정
> - **왜 이 위치/도구를 쓰나?:** `terraform fmt -recursive`는 현재 Terraform 코드의 들여쓰기/형식을 자동 정리함. AWS 리소스는 변경하지 않음.


**정상 결과 기준**

명령이 오류 없이 끝나고 일부 `.tf` 파일명이 출력될 수 있음.


```cmd
terraform fmt -recursive
```

## 28-2. Init

> **이 단계의 작업 정보**
> - **작업 종류:** Terraform CLI 명령
> - **작업 위치:** `ICT_Final_Project\terraform`
> - **사용 도구:** CMD / PowerShell / Windows Terminal / IDE Terminal 모두 가능
> - **대상 계정/환경:** Terraform 설정의 source/target AWS 계정
> - **왜 이 위치/도구를 쓰나?:** `terraform init`은 현재 폴더에서 필요한 Provider를 준비하고 Terraform 작업 폴더로 초기화함. AWS 리소스는 아직 생성하지 않음.


**정상 결과 기준**

마지막에 `Terraform has been successfully initialized!`와 유사한 성공 메시지가 보이고 `.terraform/`, `.terraform.lock.hcl`이 생성됨.


```cmd
terraform init
```

성공하면 `.terraform/`과 `.terraform.lock.hcl`이 생김.

## 28-3. Validate

> **이 단계의 작업 정보**
> - **작업 종류:** Terraform CLI 명령
> - **작업 위치:** `ICT_Final_Project\terraform`
> - **사용 도구:** CMD / PowerShell / Windows Terminal / IDE Terminal 모두 가능
> - **대상 계정/환경:** Terraform 설정의 source/target AWS 계정
> - **왜 이 위치/도구를 쓰나?:** `terraform validate`는 HCL 구성 자체가 유효한지 검사함. 실제 AWS 생성은 하지 않음.


**정상 결과 기준**

`Success! The configuration is valid.`


```cmd
terraform validate
```

정상:

```text
Success! The configuration is valid.
```

## 28-4. Plan

> **이 단계의 작업 정보**
> - **작업 종류:** Terraform CLI 명령
> - **작업 위치:** `ICT_Final_Project\terraform`
> - **사용 도구:** CMD / PowerShell / Windows Terminal / IDE Terminal 모두 가능
> - **대상 계정/환경:** Terraform 설정의 source/target AWS 계정
> - **왜 이 위치/도구를 쓰나?:** `terraform plan`은 실제 AWS 변경 전에 생성/수정/삭제 예정 내용을 미리 계산함. `-out=tfplan`으로 검토한 Plan을 파일로 저장함.


**정상 결과 기준**

`Plan: N to add, ...` 형태의 요약이 보이고 `tfplan` 파일이 생성됨.


```cmd
terraform plan -out=tfplan
```

여기서 반드시 확인:

```text
삭제(- destroy) 대상이 기존 운영 AWS 리소스로 나오지 않는지
생성 대상이 target 팀원 계정인지
VPC CIDR 10.250.0.0/16인지
Subnet 2A / 2C가 각각 2a / 2c인지
EC2가 3대인지
ALB가 2개 Subnet을 사용하는지
```

## 28-5. Apply

> **이 단계의 작업 정보**
> - **작업 종류:** Terraform CLI 명령 — 실제 AWS 변경 발생
> - **작업 위치:** `ICT_Final_Project\terraform`
> - **사용 도구:** CMD / PowerShell / Windows Terminal / IDE Terminal 모두 가능
> - **대상 계정/환경:** Terraform 설정의 source/target AWS 계정
> - **왜 이 위치/도구를 쓰나?:** `terraform apply tfplan`은 바로 앞에서 저장한 Plan을 실제 source/target AWS 계정에 반영함.


**정상 결과 기준**

Apply가 성공하면 Terraform이 생성 완료 요약과 Output들을 표시함.


```cmd
terraform apply tfplan
```

ACM DNS validation과 Passwordless DNS/SSL 준비 때문에 몇 분 이상 걸릴 수 있음.

---

# 29. `terraform apply` 직후 바로 CI/CD를 누르지 않기

> **이 단계의 성격:** 대기 + Terraform Output 확인  
> **작업 위치:** `ICT_Final_Project\terraform`  
> **이유:** EC2 리소스 생성 자체가 끝난 뒤에도 EC2 내부 `user_data`의 apt/Docker/MySQL/Passwordless 초기화가 몇 분 더 실행될 수 있기 때문임.

### 잠깐 이해하기 — `terraform output`

앞에서 `outputs.tf`에 정의한 값을 Terraform State에서 꺼내 보여주는 명령임.

예:

```text
terraform output -raw main_ec2_public_ip
```

→ 새 Main EC2의 실제 EIP만 문자열로 출력.

이 값을 GitHub Secret이나 SSH 주소에 사용함.


Terraform은 EC2 API에서 Instance가 생성됐다고 판단하면 리소스 생성 자체는 끝난 것으로 볼 수 있지만, 내부 `user_data`의 apt/Docker 설치가 몇 분 더 진행될 수 있음.

따라서 먼저 output 확인:

```cmd
terraform output
```

민감값 제외 요약:

```cmd
terraform output -raw github_secrets_summary
```

---

# 30. DNS / ACM 먼저 검증

> **작업 종류:** 터미널 DNS 확인 + AWS Console 확인  
> **터미널 실행 위치:** DNS 조회 명령은 위치 무관  
> **대상:** `tf.example.com`, `auth.tf.example.com`, ACM
> **왜 먼저 확인하나?:** GitHub CI/CD 문제를 보기 전에 Terraform이 만든 DNS/TLS 기반부터 정상인지 분리해서 검증하기 위해서임.


## 30-1. 서비스 도메인

```cmd
nslookup tf.example.com
```

A Alias 특성상 ALB 쪽 주소가 보이면 됨.

## 30-2. Passwordless

```cmd
nslookup auth.tf.example.com
```

`terraform output -raw passwordless_eip` 값으로 연결되어야 함.

## 30-3. ACM

AWS Console:

```text
AWS Certificate Manager
→ Certificates
```

`tf.example.com` 인증서가:

```text
Issued
```

여야 함.

이 인증서 검증용 CNAME을 사람이 복붙한 것이 아니라 Terraform이 생성한 것임.

---

# 31. EC2 bootstrap 완료 검증

> **작업 종류:** Terraform 자동화 결과 검증  
> **로컬 위치:** `terraform output` 명령은 `ICT_Final_Project\terraform`  
> **SSH 접속 후 위치:** Ubuntu EC2 내부  
> **중요:** 이 장의 SSH는 Docker/MySQL을 수동 설치하기 위한 것이 아니라 **Terraform `user_data`가 자동화한 결과를 확인하기 위한 검증**임.

### 로컬 명령과 EC2 내부 명령을 구분하기

이 장에는 두 종류의 명령이 나옴.

```text
terraform output ...
ssh ...
```

→ **내 Windows PC 터미널에서 실행**

```text
cloud-init status --wait
sudo docker ps
free -h
```

→ `ssh`로 접속한 뒤 **Ubuntu EC2 터미널에서 실행**

각 코드 블록 앞 설명을 보고 실행 위치를 구분함.


이 단계에서 SSH는 **설치를 위한 수동 작업이 아니라 자동화 결과 검증**에만 사용함.

## 31-1. Main EC2

먼저 EIP:

```cmd
terraform output -raw main_ec2_public_ip
```

그 다음 Windows OpenSSH가 있다면:

```cmd
ssh -i home-keypair-terraform.pem ubuntu@<MAIN_EIP>
```

접속 후:

```bash
cloud-init status --wait
sudo docker --version
sudo docker ps
free -h
```

정상이라면 `mysql-db`가 떠 있어야 함.

```bash
sudo docker exec mysql-db mysqladmin ping -uroot -p
```

비밀번호는 로컬 CMD에서:

```cmd
terraform output -raw db_password
```

로 확인함.

## 31-2. ML EC2

```cmd
terraform output -raw ml_ec2_public_ip
```

SSH 후:

```bash
cloud-init status --wait
sudo docker --version
free -h
```

이 시점에는 FastAPI 컨테이너가 없어도 정상임. 기존 Python CI/CD가 아직 실행되지 않았기 때문임.

## 31-3. Passwordless EC2

브라우저:

```text
https://auth.tf.example.com:8143
```

또는 터미널 예시(CMD):

```cmd
curl -I https://auth.tf.example.com:8143
```

관리자 화면으로 연결되고 인증서 오류가 없어야 SSL 자동화 성공임.

문제가 있으면 Passwordless EIP로 SSH하여 **수정 작업부터 하지 말고 먼저 원인을 확인**함.

```bash
cloud-init status --long
sudo tail -n 300 /var/log/cloud-init-output.log
sudo docker ps
sudo docker logs --tail 200 server
```

---

# 32. Passwordless에서 남는 외부 서비스 수동 작업

> **작업 종류:** 외부 서비스 웹 작업  
> **작업 위치:** 로컬 프로젝트 폴더와 관계없음  
> **사용 도구:** 웹 브라우저  
> **대상:** Passwordless Alliance Members + 방금 Terraform이 만든 X1280 관리자 페이지  
> **왜 수동인가?:** AWS 리소스 생성 실패가 아니라 `setting.ap`, Server ID/Key처럼 Passwordless 외부 서비스가 사용자에게 발급하는 최초 등록 절차이기 때문임.

이 장에서는 MobaXterm으로 서버를 설치하지 않음.

Terraform이 이미:

```text
Passwordless EC2
Docker
X1280
Let's Encrypt SSL
```

을 준비했으며, 여기서는 외부 서비스 등록만 진행함.


여기부터는 Terraform이 못해서 실패한 것이 아니라 **Passwordless Alliance 외부 관리 서비스에서 발급해야 하는 정보**임.

중간 프로젝트 때 실제 사용했던 순서대로 진행함.

## 32-1. Members 사이트 로그인

Passwordless Alliance Members 사이트에 로그인함.

## 32-2. 서비스 추가

테스트 모드로 새 서비스 생성.

예시:

```text
Service name: Rentversal_Terraform_Test
Service domain: auth.tf.example.com
```

UI에서 서비스 IP/사설 IP/허용 IP 입력을 요구하면 Terraform으로 새로 만든 Passwordless EIP를 사용함.

확인:

```cmd
terraform output -raw passwordless_eip
```

## 32-3. 도메인 검증

`auth.tf.example.com`가 이미 Terraform으로 Passwordless EIP를 가리키므로 Members의 도메인 검증을 진행함.

## 32-4. `setting.ap` 다운로드

서비스 등록/검증 완료 후 라이선스 설정 파일 `setting.ap`를 다운로드하여 안전하게 보관함.

## 32-5. X1280 관리자 페이지에 업로드

브라우저:

```text
https://auth.tf.example.com:8143
```

`setting.ap` 파일 선택 → 업로드.

중간 프로젝트 초기 관리자 계정 절차와 동일하게 로그인함.

## 32-6. Server ID / Server Key 발급

관리자 페이지의 서비스 서버 설정에서:

```text
Server ID
Server Key
```

를 발급받음.

**Server Key는 한 번만 표시되는 절차일 수 있으므로 즉시 안전하게 저장함.**

## 32-7. REST API 설정

API 사용 종류를:

```text
REST
```

로 선택하고 저장함.

## 32-8. GitHub Secrets용 값 정리

```text
PASSWORDLESS_CORP_ID
PASSWORDLESS_SERVER_ID
PASSWORDLESS_SERVER_KEY
```

을 확보함.

`PASSWORDLESS_AUTH_SERVER_URL`은 Terraform이 이미 출력 가능함.

```cmd
terraform output -raw passwordless_auth_server_url
```

---

# 33. GitHub Secrets를 새 인프라에 맞추기

> **작업 종류:** GitHub 웹 설정 + Terraform Output 조회  
> **Terraform 명령 위치:** `ICT_Final_Project\terraform`  
> **GitHub 작업 위치:** GitHub Repository → Settings → Secrets and variables → Actions  
> **대상:** Terraform 실험용 Repository를 권장  
> **왜 하는가?:** 기존 CI/CD YAML은 그대로 두고, 배포 대상 IP/DB/S3/Passwordless 값만 새 target AWS 환경으로 바꾸기 위해서임.

### 작업 순서

```text
1. 로컬 terraform 폴더에서 terraform output으로 새 값 확인
2. 브라우저에서 GitHub Repository 열기
3. Settings
4. Secrets and variables
5. Actions
6. 아래 표의 Secret 값을 새 값으로 등록/수정
```

> `terraform output ...` 명령을 GitHub 웹사이트에 입력하는 것이 아님.  
> 로컬 터미널에서 값을 확인한 뒤 그 **결과값**을 GitHub Secret에 넣는 것임.


현재 실제 CD 파일을 기준으로 **Terraform 때문에 바뀌는 값**을 아래처럼 연결함.

| GitHub Secret | 새 값 |
|---|---|
| `EC2_HOST` | `terraform output -raw main_ec2_public_ip` |
| `ML_EC2_HOST` | `terraform output -raw ml_ec2_public_ip` |
| `ML_EC2_PRIVATE_IP` | `terraform output -raw ml_ec2_private_ip` |
| `EC2_KEY` | `home-keypair-terraform.pem` 파일 전체 내용 |
| `DB_URL` | `terraform output -raw db_url` |
| `DB_USERNAME` | `terraform output -raw db_username` |
| `DB_PASSWORD` | `terraform output -raw db_password` |
| `S3_BUCKET` | `terraform output -raw s3_bucket` |
| `S3_REGION` | `terraform output -raw s3_region` |
| `S3_ACCESS_KEY` | `terraform output -raw s3_access_key` |
| `S3_SECRET_KEY` | `terraform output -raw s3_secret_key` |
| `PASSWORDLESS_AUTH_SERVER_URL` | `terraform output -raw passwordless_auth_server_url` |
| `PASSWORDLESS_CORP_ID` | Passwordless 수동 발급 값 |
| `PASSWORDLESS_SERVER_ID` | Passwordless 수동 발급 값 |
| `PASSWORDLESS_SERVER_KEY` | Passwordless 수동 발급 값 |

`EC2_KEY` 확인은 CMD에서:

```cmd
type home-keypair-terraform.pem
```

BEGIN/END 줄까지 전부 Secret 값으로 넣음.

## 33-1. 바꾸지 않아도 되는 기존 Secret 예

새 AWS 인프라 주소와 무관한 값들은 기존 것을 재사용할 수 있음.

```text
DOCKER_USERNAME
DOCKER_PASSWORD
FRONT_DOCKER_IMAGE
FRONT_DOCKER_CONTAINER
BACK_DOCKER_IMAGE
BACK_DOCKER_CONTAINER
ML_DOCKER_IMAGE
ML_DOCKER_CONTAINER
JWT_PRIVATE_KEY
JWT_PUBLIC_KEY
MAIL_...
KAKAO_...
GOOGLE_...
NAVER_...
VITE_KAKAO_MAP_KEY
```

단, OAuth 공급자 콘솔에서 허용 Redirect URI를 도메인 기준으로 제한하고 있다면 `tf.example.com` 추가가 필요할 수 있으며 이것은 AWS/Terraform 영역이 아니라 외부 서비스 설정임.

---

# 34. 현재 Spring CD에서 반드시 알고 있어야 하는 한 가지 제한

현재 `Spring_cd.yml`에는 다음 값이 GitHub Secret이 아니라 YAML에 직접 들어가 있음.

```text
FRONTEND_BASE_URL=https://example.com
```

따라서 **CI/CD YAML을 정말 한 줄도 수정하지 않는다는 이번 원칙을 유지하면**, 새 Terraform 도메인에서 일반 서비스/인프라 검증은 가능하지만 소셜 로그인 성공 후 프론트 Redirect처럼 `FRONTEND_BASE_URL`을 사용하는 일부 흐름은 기존 운영 도메인으로 돌아갈 수 있음.

이건 Terraform 실패가 아님.

이번 실험의 성공 기준은:

```text
새 AWS 인프라 재현
DNS/HTTPS 정상
React/Spring/FastAPI 배포 정상
DB/ML/S3/Passwordless 연결 구조 재현
```

으로 잡음.

나중에 테스트 도메인에서 OAuth까지 완전 독립시키고 싶다면 `FRONTEND_BASE_URL`도 Secret으로 빼는 작은 CI/CD 개선이 필요하지만 **이 가이드에서는 사용자의 요청대로 기존 CI/CD 파일을 수정하지 않음**.

---

# 35. 기존 CI/CD 실행

> **작업 종류:** GitHub Actions 실행/트리거  
> **작업 위치:** GitHub 웹사이트 또는 Git push  
> **Terraform 폴더에서 실행하는 작업:** 아님  
> **기존 YAML 수정:** 하지 않음  
> **목적:** Terraform이 준비한 새 EC2에 기존 React/Spring/Python Docker 배포 Workflow를 그대로 실행함.

여기서 역할을 다시 구분하면:

```text
Terraform
→ AWS 인프라 + 서버 기본 실행환경 준비

기존 GitHub Actions
→ React / Spring / FastAPI Docker Image 배포
```

임.


현재 CI는 세 개 모두:

```text
main branch push
+
해당 폴더 path 변경
```

일 때 실행됨.

```text
Spring CI -> brentversal/**
React CI  -> frentversal/**
Python CI -> prentversal/**
```

그리고 각 CI 성공 후 현재 CD의 `workflow_run`이 이어짐.

## 35-1. 테스트용 Repository를 새로 만든 경우

**Secrets를 먼저 등록하고**, 그 다음 프로젝트 코드를 처음 `main`에 push하면 세 폴더가 모두 새 파일이므로 CI가 자연스럽게 실행됨.

## 35-2. 기존 Repository에서 Secret만 바꿔 실험하는 경우

GitHub Actions에서 기존 성공 CI Run을 `Re-run all jobs`한 뒤 해당 CD가 다시 생성되는지 확인함.

만약 해당 Repository 상황에서 재실행이 CD trigger로 이어지지 않는다면 YAML을 바꾸는 대신 각 component 경로 안의 무해한 문서 변경을 `main`에 반영하여 기존 push/path trigger를 사용함.

핵심은 **기존 workflow 파일 자체를 교체하거나 Terraform용으로 다시 쓰지 않는 것**임.

---

# 36. 배포 후 검증 순서

순서를 섞지 말고 아래대로 확인함.

## 36-1. React / ALB

브라우저:

```text
https://tf.example.com
```

정상 화면이 나오면:

```text
Route53 -> ALB :443 -> TG :80 -> Main EC2 -> React/Nginx
```

흐름이 성공한 것임.

AWS Target Group도:

```text
healthy
```

여야 함.

## 36-2. Spring

Main EC2:

```bash
sudo docker ps
sudo docker logs --tail 200 <BACK_DOCKER_CONTAINER>
```

다음 오류가 없어야 함.

```text
Communications link failure
Connection refused
HikariPool connection error
```

## 36-3. MySQL

Main EC2:

```bash
sudo docker ps
```

```text
mysql-db
```

확인.

Spring 기능 중 로그인/매물 조회 등 DB 사용 기능을 실제로 실행해봄.

## 36-4. ML

Main EC2에서:

```bash
curl http://10.250.1.20:8000/health
```

또는 Terraform 값 사용:

```text
http://<terraform output ml_ec2_private_ip>:8000/health
```

정상 예:

```json
{"status":"ok"}
```

그 다음 실제 시세예측 기능 1회 실행.

## 36-5. S3

서비스에서 파일/이미지 업로드 기능 1회를 실행한 뒤 팀원 target AWS S3 Bucket에 Object가 생겼는지 확인함.

## 36-6. Passwordless

`setting.ap`, Server ID/Key, REST 설정과 GitHub Secret 반영까지 끝낸 뒤 실제 Passwordless 기능을 테스트함.

---

# 37. 이것까지 되면 "재현 성공"이라고 판단

- [ ] 팀원 AWS 계정에 `HOME-VPC` 생성됨
- [ ] Public Subnet 2A / 2C 생성됨
- [ ] Route Table / IGW 자동 연결됨
- [ ] EC2 3대가 모두 2A에 생성됨
- [ ] 2C에는 EC2가 없음
- [ ] Docker 설치를 위해 MobaXterm에서 설치 명령을 치지 않음
- [ ] Main EC2 MySQL이 자동 실행됨
- [ ] Passwordless X1280이 자동 실행됨
- [ ] Passwordless SSL이 자동 발급됨
- [ ] ALB + Target Group 생성됨
- [ ] ACM 인증서가 DNS 검증까지 자동으로 `Issued` 됨
- [ ] `tf.example.com` -> ALB 자동 연결됨
- [ ] `www.tf.example.com` -> ALB 자동 연결됨
- [ ] `auth.tf.example.com` -> Passwordless EIP 자동 연결됨
- [ ] S3 Bucket / IAM Key 생성됨
- [ ] GitHub Secrets를 새 값으로 설정함
- [ ] 기존 React CI/CD로 Main EC2 배포 성공
- [ ] 기존 Spring CI/CD로 Main EC2 배포 성공
- [ ] 기존 Python CI/CD로 ML EC2 배포 성공
- [ ] 브라우저로 Terraform 환경 접속 성공
- [ ] Spring -> MySQL 정상
- [ ] Spring -> ML Private IP 정상
- [ ] Spring -> S3 정상
- [ ] Passwordless 외부 최초 등록 절차 완료 후 기능 정상

여기까지 되면 단순히 `.tf` 파일만 써본 것이 아니라 **실제로 다른 AWS 계정에 재현하고 애플리케이션까지 다시 배포한 경험**이 됨.

---

# 38. 자주 발생할 수 있는 오류

## 38-1. `InvalidClientTokenId` / 잘못된 계정에 생성됨

확인:

```cmd
aws sts get-caller-identity --profile rentversal-source
aws sts get-caller-identity --profile rentversal-target
```

`terraform.tfvars` profile 이름 확인.

## 38-2. Route53 `AccessDenied`

원본 source profile에 `example.com` Hosted Zone record 변경 권한이 없는 상태임.

Terraform이 target 리소스를 만드는 권한과 **source 부모 DNS 위임 권한은 별개**임.

## 38-3. ACM이 `Pending validation`에서 오래 멈춤

확인:

```cmd
nslookup -type=NS tf.example.com
```

팀원 target Hosted Zone의 Name Server들과 맞는지 확인.

```cmd
terraform output target_child_zone_name_servers
```

## 38-4. Passwordless cloud-init에서 certbot 실패

확인 순서:

```text
auth.tf.example.com가 Passwordless EIP를 가리키는가
EIP association이 완료됐는가
PASSWORDLESS-SG 80이 0.0.0.0/0에 열려 있는가
Let's Encrypt rate limit에 걸리지 않았는가
```

로그:

```bash
sudo tail -n 300 /var/log/cloud-init-output.log
```

## 38-5. GitHub Actions SSH timeout

확인:

```text
EC2_HOST = Main EIP인가
ML_EC2_HOST = ML EIP인가
EC2_KEY = 새 PEM 전체 내용인가
SG 22가 현재 GitHub-hosted Runner에서 접근 가능하게 되어 있는가
```

## 38-6. Spring이 MySQL 연결 실패

Main EC2:

```bash
sudo docker ps
sudo docker logs --tail 100 mysql-db
```

GitHub Secrets:

```text
DB_URL
DB_USERNAME
DB_PASSWORD
```

을 `terraform output`과 다시 비교함.

## 38-7. ALB Target Group이 unhealthy

Terraform 직후 React 배포 전이면 정상적인 상태일 수 있음.

React CD 완료 후에도 unhealthy라면:

```text
React/Nginx container 실행 여부
Main EC2 port 80 listen 여부
Main SG 80 Source가 ALB SG인지
Target Group port 80인지
```

확인.

## 38-8. Spring -> FastAPI 실패

```text
ML 컨테이너가 Python CD로 실제 실행됐는가
ML_EC2_PRIVATE_IP가 10.250.1.20 또는 Terraform output과 맞는가
ML-SG 8000 Source가 Main SG인지
```

확인.

## 38-9. S3 Bucket Policy가 public access block 때문에 실패

팀원 계정의 **S3 account-level Block Public Access**부터 확인함.

이 설정은 계정 전체 버킷에 영향을 주므로 동의 없이 끄지 않음.

---

# 39. 선택 사항 — 기존 MySQL 데이터를 새 환경으로 옮기기

> **필수 여부:** 선택 사항 — 하지 않아도 Terraform 재현 실습은 성공  
> **기본 도구:** MySQL Workbench  
> **목적:** 기존 DB의 테이블/데이터까지 새 MySQL Container에 넣고 싶을 때만 진행  
> **Terraform 역할:** MySQL 실행환경까지 생성. 기존 DB 데이터 자체는 Terraform이 이전하지 않음.

이 장은 Terraform 실험이 끝난 후 데이터까지 데모하고 싶을 때만 진행함.


Terraform 성공과 무관함. 데이터까지 데모하고 싶을 때만 함.

## 39-1. 기존 DB를 MySQL Workbench로 Export

기존 운영 DB Connection으로 접속.

```text
Server
→ Data Export
```

스키마:

```text
rentversal
```

선택 후:

```text
Dump Structure and Data
Export to Self-Contained File
```

예:

```text
rentversal_backup.sql
```

`Start Export`.

## 39-2. 새 Terraform MySQL에 Workbench로 연결

3306은 인터넷에 열지 않았으므로 **Standard TCP/IP over SSH** 사용.

MySQL Workbench → 새 Connection:

```text
Connection Method:
Standard TCP/IP over SSH

SSH Hostname:
<terraform output main_ec2_public_ip>:22

SSH Username:
ubuntu

SSH Key File:
home-keypair-terraform.pem

MySQL Hostname:
127.0.0.1

MySQL Server Port:
3306

Username:
root

Password:
terraform output -raw db_password 값
```

`Test Connection`.

이 구조임.

```text
내 PC
  │ SSH 22
  ▼
Main EC2
  │ localhost:3306
  ▼
MySQL Docker
```

따라서 3306을 인터넷에 열 필요가 없음.

## 39-3. Import

Workbench:

```text
Server
→ Data Import
→ Import from Self-Contained File
→ rentversal_backup.sql 선택
→ Default Target Schema = rentversal
→ Start Import
```

완료 후 테이블/row 확인.

## 39-4. CLI로 하고 싶을 때

기존 서버에서 Docker MySQL dump 예:

```bash
sudo docker exec mysql-db mysqldump -uroot -p rentversal > rentversal_backup.sql
```

비밀번호는 프롬프트에서 입력하는 방식을 권장함.

복원은 상황에 따라 SSH/SCP 후 target MySQL에 넣을 수 있지만, 현재 사용 도구가 Workbench이므로 이 가이드에서는 Workbench 방식을 기본으로 함.

---

# 40. 선택 사항 — 기존 S3 Object를 새 Bucket으로 복사

> **필수 여부:** 선택 사항  
> **작업 종류:** AWS CLI 데이터 복사  
> **실행 위치:** 로컬 폴더 어디든 가능하지만, 백업 파일을 모을 별도 폴더에서 진행 권장  
> **대상:** source S3 Bucket → 로컬 폴더 → target S3 Bucket  
> **Terraform 역할:** Bucket/Policy/IAM 생성. 기존 Object 내용은 별도 데이터 이전 대상임.


Terraform은 **Bucket이라는 인프라**를 재현함.

```text
Terraform
→ Bucket / Policy / IAM 생성

aws s3 sync
→ Bucket 안 실제 Object 데이터 복사
```

역할이 다름.

## 40-1. 가장 안전한 두 단계 방식

로컬 폴더 생성:

```cmd
mkdir s3-backup
```

원본 계정에서 다운로드:

```cmd
aws s3 sync s3://<기존버킷이름> .\s3-backup --profile rentversal-source
```

새 Bucket 확인:

```cmd
terraform output -raw s3_bucket
```

팀원 target Bucket으로 업로드:

```cmd
aws s3 sync .\s3-backup s3://<새버킷이름> --profile rentversal-target
```

검증:

```cmd
aws s3 ls s3://<새버킷이름> --recursive --profile rentversal-target
```

## 40-2. 왜 direct cross-account sync를 기본으로 하지 않는가

한 명령으로 bucket-to-bucket을 바로 복사하려면 source/target 양쪽 권한과 cross-account S3 policy를 추가로 설계해야 함.

이번 실습의 목적은 데이터 마이그레이션이 아니라 Terraform IaC 재현이므로 **로컬을 중간에 둔 2단계 방식이 이해하기 쉽고 안전함**.

---

# 41. Passwordless 기존 데이터를 복제하지 않는 것을 권장하는 이유

X1280은 Docker volume만 복사한다고 끝나는 일반 DB가 아니라 서비스 등록/`setting.ap`/도메인/Server ID/Key 관계가 있음.

따라서 다른 AWS 계정 재현 실험에서는:

```text
새 X1280 서버
→ 새 테스트 서비스 등록
→ 새 setting.ap
→ 새 Server ID / Key
```

로 시작하는 것을 기본으로 함.

기존 Passwordless volume을 통째로 복사하는 것은 라이선스/도메인 관계를 확인하지 않은 상태에서는 권장하지 않음.

---

# 42. Terraform State에서 꼭 이해해야 하는 것

### 이 시점에 State를 다시 보는 이유

실습을 끝낼 때 `terraform destroy`가 어떤 AWS 리소스를 지워야 하는지 알 수 있는 것도 State 덕분임.

쉽게 말해 State는:

```text
Terraform 코드 이름
↕
실제 AWS Resource ID
```

의 관리 장부임.

앞에서 짧게 설명했지만, 이제 삭제/보안과 직접 연결되므로 민감정보 문제까지 다시 확인함.


이번 실습의 `terraform.tfstate`에는 단순한 리소스 ID만 있는 것이 아님.

이 구성에서는 다음 민감값도 들어갈 수 있음.

```text
생성한 EC2 Private Key
MySQL Password
S3 Secret Access Key
Passwordless keystore password
user_data 내용
```

따라서:

```text
*.tfstate Git Commit 금지
terraform.tfvars Git Commit 금지
*.pem Git Commit 금지
```

가 매우 중요함.

면접에서 물어보면:

> 이번 개인 재현 실습은 local state로 진행했지만, 실제 팀/운영 환경에서는 암호화된 remote backend와 제한된 IAM 권한, state locking을 사용해야 한다고 이해하고 있습니다.

라고 설명하면 됨.

---

# 43. 실험 종료 전 GitHub부터 정리

`terraform destroy` 전에 CI/CD가 target 서버로 다시 배포되지 않게 해야 함.

테스트 Repository를 사용했다면 Actions를 더 이상 실행하지 않으면 됨.

기존 Repository Secrets를 임시 변경했다면 **원래 운영값으로 복원한 뒤** destroy하는 것이 안전함.

---

# 44. `terraform destroy`

> **이 단계의 작업 정보**
> - **작업 종류:** Terraform CLI 명령 — 실습용 AWS 리소스 실제 삭제
> - **작업 위치:** `ICT_Final_Project\terraform`
> - **사용 도구:** 어떤 터미널이든 가능
> - **대상 계정/환경:** source/target AWS 계정
> - **왜 이 위치/도구를 쓰나?:** 현재 폴더의 Terraform State와 `.tf` 설정을 기준으로 이 실습에서 관리 중인 리소스를 찾아 삭제해야 하기 때문임.

### 잠깐 이해하기 — `destroy`

`terraform destroy`는 AWS 계정을 초기화하는 명령이 아님.

Terraform State가 현재 관리 중인 **이 실습 리소스들**을 삭제하는 명령임.

따라서 destroy 전에:

```text
현재 GitHub Secrets/배포 대상 확인
중요 데이터 백업 확인
terraform plan -destroy 확인
```

을 먼저 수행함.


먼저 삭제 계획 확인:

```cmd
terraform plan -destroy
```

그 다음:

```cmd
terraform destroy
```

확인 질문에:

```text
yes
```

입력.

이번 테스트 S3 Bucket은 `force_destroy = true`라서 내부에 테스트 Object가 있어도 Terraform이 Bucket을 삭제할 수 있음.

**중요:** 선택적 데이터 이전으로 중요한 실제 파일까지 넣었다면 destroy 전에 별도 백업 여부를 다시 확인함.

---

# 45. destroy 후 AWS Console에서 마지막 검증

팀원 target 계정에서 다음이 남지 않았는지 확인.

```text
EC2 3대
EIP 3개
ALB
Target Group
VPC
S3 Bucket
IAM project-s3-uploader-tf
ACM Certificate
Route53 tf.example.com Hosted Zone
```

원본 source 계정의 `example.com` Hosted Zone에서도:

```text
tf.example.com NS Record
```

가 Terraform에 의해 함께 삭제되었는지 확인.

Passwordless Members에서 만든 외부 테스트 서비스는 Terraform이 관리하지 않으므로 필요하면 Members 사이트에서 직접 삭제함. 테스트 모드 자동 만료 정책이 적용되는 경우에도 화면에서 상태를 확인함.

---

# 46. 로컬 민감 파일 정리

> **작업 종류:** 로컬 파일 삭제  
> **작업 위치:** `ICT_Final_Project\terraform`  
> **대상:** 실습 중 생성된 PEM/State 등  
> **주의:** AWS 리소스가 `terraform destroy`로 정상 삭제된 것을 확인하기 전에 State 파일부터 지우면 안 됨.


실험 결과를 캡처/기록한 뒤 더 이상 필요 없다면:

```cmd
del home-keypair-terraform.pem
```

state까지 폐기할 계획이고 모든 AWS 리소스가 destroy된 것을 확실히 확인했다면 `terraform.tfstate*`도 안전하게 정리할 수 있음.

단, destroy 전에 state를 먼저 지우면 Terraform이 자신이 만든 리소스를 추적하지 못하므로 **절대 순서를 바꾸지 않음**.

---

# 47. Git에 커밋할 것 / 하지 않을 것

## 커밋해도 되는 것

```text
*.tf
scripts/*.tftpl
terraform.tfvars.example
.terraform.lock.hcl
.gitignore
README/가이드 문서
```

## 커밋하면 안 되는 것

```text
terraform.tfvars
*.tfstate
*.tfstate.*
*.pem
실제 AWS Access Key
실제 Passwordless Server Key
```

---

# 48. GitHub / 포트폴리오에서 보여주면 좋은 증거

실험하면서 다음 화면을 캡처해두면 면접에서 설명하기 좋음.

1. `terraform plan` 결과
2. `terraform apply` 성공 화면
3. 팀원 AWS 계정의 VPC/Subnet 화면
4. EC2 3대가 2A에 있는 화면
5. ALB + Target Group 화면
6. ACM `Issued`
7. Route53 `tf`, `www.tf`, `auth.tf` 레코드
8. Main EC2 `docker ps`에서 자동 생성된 `mysql-db`
9. Passwordless `docker ps`에서 자동 생성된 `server`
10. GitHub Actions 기존 CI/CD가 새 EC2로 성공한 화면
11. `https://tf.example.com` 접속 화면
12. 마지막 `terraform destroy` 성공 화면

**Access Key, Secret, Server Key, private key는 캡처에서 반드시 가림.**

---

# 49. 이력서에 적을 문구

짧게 쓰면:

> **Terraform 기반 AWS Infrastructure as Code(IaC) 적용** — 수동 구축한 VPC, Public Subnet, IGW, Route Table, Security Group, EC2, ALB/Target Group, Route 53, ACM, S3 구조를 코드화하고, 별도 AWS 계정에 Cross-account DNS 위임부터 EC2 Docker/MySQL/Passwordless 초기화까지 재현 후 기존 GitHub Actions CI/CD를 통해 애플리케이션 재배포 검증

조금 짧게:

> Terraform으로 기존 AWS 인프라를 IaC화하고 별도 AWS 계정에 동일 논리 환경을 재구축하여 기존 GitHub Actions CI/CD 재배포까지 검증

---

# 50. 면접에서 30초 설명

> 처음에는 AWS Console에서 VPC, Subnet, EC2, ALB, Route 53 같은 인프라를 직접 구축했습니다. 이후 같은 환경을 다른 계정에서도 재현할 수 있도록 Terraform으로 IaC화했습니다. Terraform으로 네트워크와 EC2, ALB, ACM DNS 검증, Route 53, S3를 만들고 EC2 User Data로 Docker와 MySQL, Passwordless 실행환경까지 초기화했습니다. 그 다음 Terraform output에 맞춰 GitHub Secrets만 변경하고 기존 React, Spring, Python GitHub Actions CI/CD를 그대로 실행해서 별도 AWS 계정에 서비스를 다시 배포했습니다. 운영 데이터 자체는 인프라와 분리해서 선택적으로 마이그레이션하도록 했습니다.

---

# 51. 면접 예상 질문과 답변 포인트

## Q1. Terraform을 왜 썼나요?

```text
수동 콘솔 구축을 코드로 재현하기 위해
환경 재구축 시간을 줄이기 위해
변경 내용을 코드/Git으로 추적하기 위해
다른 AWS 계정에서 실제 재현되는지 검증하기 위해
```

## Q2. Docker 설치도 Terraform 역할인가요?

> EC2 자체는 Terraform이 만들고, 처음 부팅 시 필요한 서버 bootstrap은 EC2 `user_data`로 전달했습니다. 애플리케이션 이미지 build/deploy는 기존 GitHub Actions가 담당하도록 경계를 나눴습니다.

## Q3. 왜 React/Spring/FastAPI까지 Terraform에서 `docker run`하지 않았나요?

> 이미 프로젝트에 CI/CD가 있고 애플리케이션 릴리스 주기와 인프라 변경 주기를 분리하고 싶었기 때문입니다. Terraform은 서버가 배포를 받을 준비까지, GitHub Actions는 애플리케이션 컨테이너 배포를 담당했습니다. 단, CI/CD가 관리하지 않는 MySQL과 Passwordless의 최초 실행환경은 bootstrap에 포함했습니다.

## Q4. 왜 MySQL 데이터는 Terraform으로 옮기지 않았나요?

> Terraform state는 인프라 상태를 관리하는 것이 목적이고 운영 데이터 마이그레이션 도구가 아니기 때문입니다. 필요하면 MySQL Workbench dump/restore를 별도 절차로 수행합니다.

## Q5. S3 Bucket은 만들었는데 기존 파일은 왜 안 생기나요?

> Bucket이라는 인프라 생성과 Object 데이터 복사는 별개입니다. Object는 필요할 때 `aws s3 sync` 등으로 이전합니다.

## Q6. 다른 계정인데 도메인은 어떻게 했나요?

> 운영 도메인을 덮어쓰지 않고 `tf.example.com`라는 child zone을 target 계정에 만들었습니다. source AWS Provider로 원본 `example.com` Hosted Zone에 NS delegation을 만들고 target Provider로 child zone과 레코드를 관리했습니다.

## Q7. ACM 검증도 수동으로 했나요?

> 아니요. ACM certificate의 `domain_validation_options`에서 검증 CNAME을 받아 Route53 record를 Terraform으로 만들고 `aws_acm_certificate_validation`까지 연결했습니다.

## Q8. Passwordless도 ACM을 썼나요?

> Main 서비스 HTTPS는 ALB+ACM이지만 Passwordless X1280은 ALB 뒤가 아니라 EIP에 직접 연결된 구조라 별개의 SSL이 필요했습니다. 기존 프로젝트 방식인 Let's Encrypt를 `user_data`로 자동화했습니다.

## Q9. 정말 완전 자동인가요?

> AWS 리소스와 EC2 bootstrap은 자동화했습니다. 다만 Passwordless Alliance Members의 서비스 생성, `setting.ap`, Server Key 발급 같은 외부 SaaS 관리 절차는 Terraform이 관리하는 AWS 리소스가 아니어서 수동으로 분리했습니다.

## Q10. Terraform state는 안전한가요?

> 이 실습에서는 local state를 썼고 Git에는 제외했습니다. state에 key/password 같은 민감정보가 들어갈 수 있다는 점을 확인했고, 실제 팀 운영이라면 암호화된 remote backend, locking, 최소 IAM 권한을 적용해야 합니다.

## Q11. Kubernetes도 같이 썼나요?

> 아닙니다. 현재 프로젝트는 EC2 + Docker 구조이고 Kubernetes/EKS를 사용하지 않습니다. 이번 목적은 기존 실제 인프라를 Terraform으로 재현하는 것이어서 아키텍처를 EKS로 바꾸지 않았습니다.

---

# 52. 이번 실습에서 실제로 배웠다고 말할 수 있는 Terraform 항목

실제로 끝까지 수행했다면 다음은 이력서에서 단순 키워드가 아니라 경험으로 설명 가능함.

```text
Terraform init / fmt / validate / plan / apply / destroy
Provider / Aliased Provider
Cross-account AWS Profile
Variables / Locals / Outputs
Sensitive Output
Terraform State
VPC / Subnet / IGW / Route Table
Security Group Reference
EC2 / EIP / Key Pair
EC2 User Data
ALB / Target Group / Listener
Route53 Hosted Zone / Record / NS Delegation
ACM DNS Validation
S3 / IAM / Access Key
random provider
TLS provider
resource dependency graph
Terraform output -> GitHub Secrets -> 기존 CI/CD 연동
Infrastructure와 Application Deployment의 책임 분리
Infrastructure와 Data Migration의 책임 분리
```

---

# 53. 마지막 체크 — 이 실습의 핵심 스토리

이 프로젝트에서 중요한 말은:

```text
"Terraform 코드를 작성했다"
```

에서 끝나는 것이 아님.

최종적으로 말할 수 있어야 하는 것은:

> **AWS Console에서 직접 구축했던 전세역전 인프라를 Terraform으로 코드화했고, 실제로 다른 AWS 계정에 VPC부터 Route53/ACM, EC2 bootstrap까지 재현한 뒤 기존 GitHub Actions CI/CD를 수정하지 않고 새 인프라에 다시 배포해봤습니다.**

임.

이게 이번 Terraform 작업의 최종 완료 조건임.

---

# 부록 A. 현재 프로젝트 사실과 이번 Terraform 재현용 추가 설계 구분

## 프로젝트에서 확인된 사실

```text
Region ap-northeast-2
HOME-VPC 10.250.0.0/16
2A 10.250.1.0/24 / 2C 10.250.2.0/24
EC2 3대는 2A
ALB는 2A+2C
Main: React/Nginx + Spring + MySQL
ML: FastAPI
Passwordless: X1280 + EIP + auth.example.com
Spring -> ML Private IP:8000
Route53 root/www -> ALB
S3 공개 읽기 + 전용 IAM 업로더
MySQL Docker image mysql:8.0
기존 GitHub Actions SSH CD
```

## Terraform 재현을 위해 추가로 정한 값

```text
tf.example.com 테스트 child domain
Main Private IP 10.250.1.10
ML Private IP 10.250.1.20
Passwordless Private IP 10.250.1.30
Main/ML에도 CI/CD용 EIP 부여
random DB password
S3 bucket account id + random suffix
Cross-account Route53 provider
Passwordless Let's Encrypt 비대화형 자동화 + renew hook
```

즉 이 값들을 **기존 운영 환경의 원래 값이었다고 설명하면 안 됨**. 재현성과 자동화를 위해 Terraform 실험에서 명시적으로 정한 값임.

---

# 부록 B. 참고한 원본 범위

이 가이드는 다음 실제 자료의 구조를 기준으로 작성함.

```text
전세역전 AWS 인프라 전체 명세
프로젝트 Hyeonmin 브랜치의 현재 React/Spring/Python CI/CD YAML
프로젝트 Spring production 환경변수 구조
수업 Terraform 실습 자료
중간 프로젝트 Passwordless 적용 가이드
AWS Infra 구축 및 Passwordless 초기 세팅 자료
ML EC2 구축/Private IP 연결 가이드
```

그리고 Terraform AWS Provider 6.x의 현재 resource 형태와 Canonical Ubuntu AWS AMI 조회 방식은 최신 공식 문서 기준으로 보강함.

---

# 부록 C. Terraform 초보자/면접 복습용 용어사전

이 부록은 실습 시작 전에 외울 필요 없음.

실습이 끝난 뒤 다시 보거나 면접 준비할 때 사용함.

| 용어 | 이 가이드에서의 쉬운 뜻 |
|---|---|
| Terraform | `.tf` 코드에 정의한 인프라를 실제 AWS에 생성/변경/삭제하는 IaC 도구 |
| IaC | Infrastructure as Code. AWS Console에서 수동으로 만들던 인프라를 코드로 정의·재현하는 방식 |
| HCL | Terraform `.tf` 파일에서 사용하는 설정 언어 |
| Provider | Terraform이 AWS 같은 외부 서비스 API와 통신하게 해주는 플러그인/연결 |
| Resource | Terraform이 새로 생성하고 관리하는 실제 대상. 예: VPC, EC2, S3 |
| Data Source | 새로 만들지 않고 기존 정보나 외부 값을 조회하는 Terraform 블록 |
| Variable | Region, IP처럼 실행 환경에 따라 바뀔 수 있는 입력값 |
| `terraform.tfvars` | Variable에 이번 실행에서 사용할 실제 값을 넣는 파일 |
| Local | Terraform 내부에서 계산한 값을 이름 붙여 반복 사용하는 값 |
| Output | Apply 후 IP, URL, Bucket 이름처럼 밖으로 꺼내 확인할 값 |
| State | Terraform 코드와 실제 AWS 리소스의 대응관계를 기억하는 관리 장부 |
| `terraform init` | 현재 폴더를 Terraform 작업 폴더로 초기화하고 Provider 등을 준비 |
| `terraform fmt` | Terraform 코드 형식을 정리 |
| `terraform validate` | Terraform 설정 구조/문법 검사 |
| `terraform plan` | 실제 변경 전 무엇이 생기고 바뀌고 삭제될지 미리 보기 |
| `terraform apply` | Plan을 실제 인프라에 적용 |
| `terraform destroy` | Terraform이 현재 관리하는 실습 리소스 제거 |
| AWS CLI Profile | 한 PC에 저장된 AWS 계정 인증정보 묶음의 이름 |
| Provider alias | 같은 종류의 Provider를 여러 연결로 사용할 때 붙이는 별명. 이번 가이드의 `aws.source` |
| Reference | `aws_vpc.home.id`처럼 다른 Terraform Resource의 실제 결과값을 가져오는 표현 |
| Dependency | 어떤 리소스가 다른 리소스보다 먼저 만들어져야 하는 관계 |
| `user_data` | EC2가 처음 부팅할 때 자동 실행할 초기화 Script |
| `templatefile` | 별도 Template 파일을 읽고 Terraform 값을 끼워 넣는 함수 |
| `.tftpl` | Terraform Template 파일 확장자로 사용하는 이름. 이번 가이드에서는 EC2 Bash Script Template |
| EIP | EC2에 연결할 수 있는 고정 Public IPv4 |
| ACM | AWS Certificate Manager. 이번 가이드에서는 Main ALB HTTPS 인증서 담당 |
| Route 53 Hosted Zone | 특정 도메인의 DNS Record들을 관리하는 공간 |
| NS Delegation | 부모 도메인에서 특정 하위 도메인의 DNS 관리를 다른 Hosted Zone에 위임하는 것 |

## 부록 C-1. 이번 실습을 한 문장으로 다시 설명

```text
기존에 콘솔로 구축한 전세역전 AWS 구조를 Terraform 코드로 정의하고,
다른 AWS 계정에 네트워크부터 EC2/ALB/Route53/ACM/S3와 서버 초기화까지 재현한 뒤,
새 인프라 값만 GitHub Secrets에 반영해서 기존 CI/CD로 애플리케이션을 다시 배포한 실습
```

이 문장을 이해하고 각 구성요소가 왜 필요한지 설명할 수 있으면 Terraform을 단순히 "써봤다"가 아니라 **직접 인프라 재현에 적용해봤다**고 설명할 수 있음.

