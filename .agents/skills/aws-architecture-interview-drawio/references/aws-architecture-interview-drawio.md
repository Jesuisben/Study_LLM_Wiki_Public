# AWS Architecture Interview / draw.io Reference

This reference defines the efficient interview pattern, AWS placement guardrails, Source of Truth format, draw.io generation contract, and validation checklist used by `SKILL.md`.

## 1. Core principle

The goal is to document **the infrastructure the user actually built**, not an idealized AWS best-practice architecture.

Use this sequence:

`Initial free-form inventory → extract known facts → gap analysis → grouped follow-up questions → resolve contradictions → Source of Truth → explicit approval → draw.io generation → full validation → handoff`

The checklist is a prompt aid, not a compulsory questionnaire. If the user already answered an item, do not ask it again.

## 2. Fact states

- `확정`: directly verified by the user or reliable project evidence.
- `미확인`: structurally important but not verified. **Do not infer it.**
- `미사용`: confirmed not used. Do not draw it.

A fact may also have a source note, such as `사용자 진술`, `AWS Console`, `Terraform`, `GitHub Actions`, `Dockerfile`, or `application config`.

Do not proceed to final approval while a **core structural fact** remains `미확인`.

## 3. First-turn interview pattern

### Required behavior

The first response should not begin a long one-question-at-a-time interview. Instead:

1. Ask the user to describe everything they already know about the AWS infrastructure in one response.
2. Show a compact question list so the user can scan it and answer as much as possible at once.
3. Explicitly allow free-form prose, numbered answers, pasted documents, screenshots, or configuration files.
4. Tell the user that unknown items may be skipped and will be narrowed down later.

### Recommended first response

> 현재 알고 있는 프로젝트의 AWS 인프라를 가능한 한 한 번에 설명해 주세요. 정확한 용어나 구조를 몰라도 괜찮습니다. 아래 질문 리스트를 보고 아는 것만 자유롭게 답하거나 번호별로 답해 주세요. 문서, AWS 콘솔 캡처, Terraform/CloudFormation, GitHub Actions, Dockerfile 같은 자료가 있다면 함께 주셔도 됩니다. 이미 답해 주신 내용은 다시 묻지 않고, 부족한 핵심 정보만 추려서 후속 질문하겠습니다.
>
> 1. 프로젝트가 어떤 서비스인지, 현재 운영 중인지/구축 중인지
> 2. 사용 중인 AWS 서비스: EC2, VPC, S3, RDS, ALB, Route 53, ACM 등
> 3. AWS Region은 어디인지
> 4. VPC는 몇 개이며 어떤 용도인지
> 5. Subnet은 몇 개이며 Public/Private, AZ를 아는지
> 6. Internet Gateway, NAT Gateway, Route Table을 사용하는지
> 7. EC2/ECS/EKS/Lambda 등 컴퓨팅 리소스는 몇 개이고 각각 무슨 역할인지
> 8. 각 서버 안에서 Docker, Nginx, React, Spring Boot, Python/FastAPI, DB 등 무엇이 실행되는지
> 9. ALB/NLB, Listener, Target Group을 사용하는지와 실제 Target이 무엇인지
> 10. Route 53 도메인과 ACM/HTTPS 인증서를 사용하는지, DNS가 어디를 가리키는지
> 11. S3, RDS, DynamoDB, EFS, EC2 내부 MySQL/PostgreSQL 등 저장소/DB를 무엇을 사용하는지
> 12. 사용자 요청이 들어와 어떤 순서로 서비스들을 거치는지, 서버끼리 어떤 API/DB/스토리지 호출을 하는지
> 13. Security Group이 어떤 리소스에 붙어 있는지
> 14. GitHub Actions, Docker Hub, ECR 등 CI/CD와 이미지 배포 구조가 있는지
> 15. 그 밖에 사용하는 AWS 서비스나 외부 API/인증 서버가 있는지
> 16. 포트폴리오 다이어그램에서 일부러 빼고 싶은 세부정보가 있는지
>
> 한 번에 전부 답하지 못해도 괜찮습니다. 모르는 항목은 `모름`이라고 적거나 건너뛰세요.

Do not demand exact AWS resource IDs, IPs, key-pair names, AMI IDs, secret names, or image tags unless they materially affect architecture.

## 4. Extract before asking

After the initial response, first build an internal fact matrix. Do not immediately send more questions.

Example:

| Domain | Fact | State | Source |
|---|---|---|---|
| Region | ap-northeast-2 | 확정 | 사용자 진술 |
| VPC | 1개 | 확정 | 사용자 진술 |
| EC2 | Main 1대, ML 1대 | 확정 | 사용자 진술 |
| ML EC2 Subnet | unknown | 미확인 | - |
| S3 | 사용 | 확정 | Spring deploy config |
| RDS | 미사용 | 미사용 | 사용자 진술 |

Then classify gaps into:

- **Blocking/core:** affects containment, resource existence, or flow. Must resolve before approval.
- **Useful but optional:** improves labels or explanation but does not change structure.
- **Unnecessary detail:** omit unless user explicitly wants it.

## 5. Grouped follow-up questions

### Default rule

Ask missing core facts in **small batches of related questions**, normally 3–10 items. The user should be able to answer the batch in one message.

Do not ask every possible domain again. Ask only items that remain `미확인` or contradictory.

Good:

> 지금 답변으로 대부분 정리됐습니다. 네트워크 쪽에서 아래 5가지만 더 확인하면 됩니다.
> 1. Main EC2와 ML EC2가 같은 VPC인가요?
> 2. 각각 어느 Subnet에 있나요?
> 3. 그 Subnet들은 Public인가요, Private인가요?
> 4. ALB는 어떤 두 개 이상의 Subnet을 사용하나요?
> 5. 두 EC2 사이 호출은 Private IP를 사용하나요?
>
> 아는 것만 번호대로 답해 주세요.

Bad:

- Turn 1: “Region이 어디인가요?”
- Turn 2: “VPC는 몇 개인가요?”
- Turn 3: “Subnet은 몇 개인가요?”
- Turn 4: “EC2는 몇 개인가요?”

Use a single-question turn only when exactly one blocking ambiguity remains or a contradiction must be resolved before other questions make sense.

### Do not re-ask

If the user already said “EC2 2대, 둘 다 Public Subnet A,” do not later ask “EC2는 몇 대인가요?” or “어느 Subnet인가요?” unless new evidence contradicts it.

## 6. If the user does not know

Group verification instructions with the unknown questions instead of creating many tiny turns.

Useful paths:

- EC2 VPC/Subnet: `AWS Console → EC2 → Instances → instance → Networking`
- Subnet Route Table: `VPC → Subnets → subnet → Route table`
- ALB Subnets: `EC2 → Load Balancers → load balancer → Network mapping`
- ALB Listener: `EC2 → Load Balancers → load balancer → Listeners and rules`
- Target Group targets: `EC2 → Target Groups → target group → Targets`
- Route 53 record: `Route 53 → Hosted zones → hosted zone → Records`
- ACM certificate: `Certificate Manager → Certificates → certificate`
- RDS network: `RDS → Databases → DB → Connectivity & security`
- Security Group attachment: open the resource → Security / Networking section

If project evidence is available, inspect it before sending the user to the console. Deployment workflows, Docker files, reverse-proxy configs, application properties, Terraform/CloudFormation, and README files often establish facts directly.

## 7. Interview domains

Use these as coverage categories, not a rigid turn order:

1. Project purpose and current/planned status
2. AWS Region(s)
3. VPC count and purpose
4. Subnets, AZs, Public/Private classification
5. Internet Gateway, NAT Gateway, Route Table
6. Compute: EC2, ECS, EKS, Lambda, others actually used
7. Processes/containers running inside each Compute resource
8. ALB/NLB, Listener, Target Group, Targets
9. Route 53, domains, DNS targets, ACM/TLS termination
10. S3, RDS, DynamoDB, EFS, ElastiCache, EC2-hosted databases
11. Security Group relationships worth showing
12. Runtime request/data flow
13. Configuration/association relationships
14. External APIs/services
15. CI/CD, registry, images, deploy targets
16. Details intentionally omitted from the portfolio diagram

Skip irrelevant domains once `미사용` is established.

## 8. AWS logical placement guardrails

These are diagram-placement guardrails, not permission to invent resources.

| Resource | Diagram placement rule |
|---|---|
| Region | Outer AWS regional boundary when useful |
| VPC | Inside Region |
| Subnet | Inside VPC |
| EC2 | Inside its actual Subnet |
| Docker/container/process | Inside the Compute resource where it executes |
| Internet Gateway | Attached to VPC; often drawn on/near the VPC boundary |
| Route Table | VPC-level resource; Subnet association is Configuration |
| ALB | VPC resource using configured Subnets; never inside one EC2 |
| Target Group | Logical group between load balancer and Targets; not an EC2 process |
| Security Group | VPC security resource applied to supported resources; not a server process |
| S3 | Regional AWS service outside the VPC/EC2/Subnet hierarchy |
| Route 53 | DNS service; not a VPC-internal runtime proxy |
| ACM | Regional certificate service; not an EC2/Subnet/VPC application |
| RDS | Managed DB using VPC networking/Subnet Group when configured |

### Mandatory correction examples

If the user says “S3 is inside EC2,” clarify whether they mean **the EC2 application uses S3**. Do not put S3 inside EC2.

If the user says “Route 53 sends the HTTP request to ALB,” distinguish DNS resolution from the later runtime connection. Do not draw Route 53 as an HTTP proxy.

If the user says “ACM is in the VPC,” clarify that ACM is a regional certificate service associated with supported endpoints; do not draw it as a VPC-hosted application.

## 9. No invented best practices

Do not add or substitute these without project evidence:

- Private Subnet
- NAT Gateway
- RDS
- CloudFront
- ECS / EKS
- Auto Scaling Group
- VPC Endpoint
- WAF
- CloudWatch
- Secrets Manager

Do not replace an EC2-hosted MySQL/PostgreSQL with RDS. Do not change Docker on EC2 into ECS/EKS.

## 10. Relationship types

### Runtime / Data Flow

Actual requests, API calls, DB access, file access, messages.

Default: solid connector with arrowhead in the actual call direction.

Examples: User → ALB, ALB → Target Group, Nginx → Spring Boot, Spring Boot → S3, Backend → External API.

### Configuration / Association

Resource association or configuration, not an application request.

Default: thin solid line without arrowhead.

Examples: ACM — ALB, ALB — Subnet A, ALB — Subnet B, Route Table — Subnet, Security Group — Resource.

Never use the same semantics for both relationship classes.

## 11. Source of Truth summary

Before generation, present at least:

```markdown
## 제가 이해한 최종 AWS 구조

### Project
- Purpose:
- Current / planned state:

### Region
- ...

### Network
- VPC:
- Subnets / AZ / Public-Private:
- Internet Gateway:
- NAT Gateway:
- Route Table:

### Compute
- Resource:
  - Type:
  - VPC/Subnet:
  - Containers/processes:

### Load Balancing
- ALB/NLB:
- Listener:
- Target Group:
- Target:

### DNS / TLS
- Route 53:
- DNS target:
- ACM:
- TLS termination:

### Storage / Database
- S3:
- RDS/DB:

### Runtime Flow
1. ...

### Configuration Relationship
- ...

### Security Group
- ...

### CI/CD
- Repository:
- CI:
- Registry:
- Images:
- Deploy target:

### Intentionally omitted from final diagram
- ...

### Confirmed unused major services
- ...
```

Then ask for **explicit approval**. If the user changes anything, update the Source of Truth and present it again. Do not generate before approval.

## 12. Pre-generation validation

- [ ] Initial free-form inventory was processed before follow-up questioning.
- [ ] Known facts were not unnecessarily re-asked.
- [ ] No core `미확인` facts remain.
- [ ] User gave explicit approval.
- [ ] AWS containment is logically valid.
- [ ] S3 is not inside EC2/Subnet/VPC.
- [ ] Route 53 is not represented as a VPC runtime server.
- [ ] ACM is not an application inside EC2/Subnet/VPC.
- [ ] ALB is not inside an EC2.
- [ ] Runtime directions match actual calls.
- [ ] Configuration relationships are not mislabeled as Runtime.
- [ ] No `미사용`/unverified service was added.
- [ ] No accidental duplicate real resources.

## 13. draw.io generation contract

After approval:

- Produce `.drawio` or diagrams.net-compatible mxGraph XML.
- Do not fake editability by embedding one flattened image.
- Make Region, VPC, Subnet, Compute, Docker areas, service cards/icons, labels, and connectors separately editable where possible.
- Prefer 16:9 landscape and a white/light background.
- Prefer left-to-right reading and orthogonal connectors.
- Keep parent labels clear with padding.
- Do not route lines through text/icons when avoidable.
- Prefer official AWS Architecture Icons and official technology logos when available.
- Do not duplicate the same real resource without a clear reason.

If 16:9 would make the architecture unreadable, ask before changing aspect ratio or splitting the diagram.

## 14. Post-generation validation

### File
- [ ] XML parses successfully.
- [ ] diagrams.net-compatible document structure exists.
- [ ] `.drawio` file exists if file creation is supported.
- [ ] The document is not one flattened image.

### Structure
- [ ] Every required Source of Truth resource exists.
- [ ] Region/VPC/Subnet/Compute containment is correct.
- [ ] Docker/process placement is correct.
- [ ] S3, Route 53, ACM placement is correct.

### Connections
- [ ] Runtime arrows point in the correct direction.
- [ ] Configuration connectors have no misleading arrowhead.
- [ ] No forbidden/unverified connection exists.
- [ ] No required connection is missing.
- [ ] Protocol/port labels match verified facts.

### Visual
- [ ] No text overlap.
- [ ] No connector unnecessarily crosses icons/text.
- [ ] Parent titles remain visible.
- [ ] Flows can be followed without ambiguity.
- [ ] Empty space and container sizes are balanced.
- [ ] Orthogonal lines are used where practical.

If any check fails, fix it and repeat the entire validation.

## 15. Final handoff

If file generation is supported, provide the `.drawio` file and state whether elements are individually editable.

Always include diagrams.net opening steps:

1. Open `https://app.diagrams.net/`
2. `File`
3. `Open From`
4. `Device`
5. Select the generated `.drawio` file

If file generation is unavailable, do not claim a file exists. State the limitation and provide complete draw.io XML when possible so the user can save it as `.drawio`.

## 16. Red flags

Stop and re-check when tempted to say:

- “I should ask every checklist question even though the user already answered most of them.”
- “One tiny question per turn is safer.”
- “This is typical AWS, so I will add it.”
- “The user probably meant this.”
- “S3 fits better inside the EC2 box.”
- “RDS looks more professional than EC2 MySQL.”
- “The summary is obvious; approval is unnecessary.”
- “The XML was generated, so it must open.”

The correct response is extraction, gap analysis, grouped clarification, validation, or correction—not repetitive interrogation or invention.
