# 전세역전 Terraform — 포트폴리오 / PPT용 최종 가이드

> **목적**
>
> 이 문서는 기존의 **다른 AWS 계정 재현 실습용 Terraform 가이드**와 별개로 사용한다.
>
> 포트폴리오 PPT의 `AWS 설계 (Terraform)` 페이지와 실제 전세역전 AWS 아키텍처에 맞춰,
> **`example.com`, `HOME-VPC`, `HOME-PUBLIC-SBN-2A/2C`, `HOME-ALB`, `HOME-ALB-TG`, Main/ML/Passwordless EC2** 구조를
> Terraform 코드로 정리하고, PPT에 바로 캡처할 수 있는 코드까지 별도로 제공한다.
>
> PPT 캡처용 코드에는 긴 부분을 `// ... 일부 코드 생략 ...`으로 줄여 두었으며,
> **각 캡처용 코드 블록은 약 40줄 이하**를 기준으로 한다.

---

# 0. 이 가이드의 기준

## 0-1. PPT에서 사용할 Terraform 설명

### 한 줄 설명

```text
Terraform(IaC)을 활용해 AWS 인프라를 코드화하고 VPC, EC2, ALB, Route 53, S3 등의 클라우드 환경을 자동 구축
```

### 조금 더 자세한 설명

```text
Terraform으로 VPC와 Multi-AZ Public Subnet, Security Group, EC2,
Application Load Balancer, Route 53, ACM, S3 등의 AWS 리소스를 코드로 정의하고
일관된 인프라 환경을 자동으로 구축했습니다.
```

### 발표할 때

```text
AWS 인프라를 콘솔에서 개별적으로 구성하는 방식이 아니라 Terraform 코드로 관리했습니다.
VPC와 Subnet부터 EC2, Security Group, ALB, Route 53까지 리소스 간 의존관계를 코드로 정의해
같은 구조의 인프라를 일관되게 구축할 수 있도록 구성했습니다.
```

---

# 1. PPT와 맞춰야 하는 실제 아키텍처

```text
Region: ap-northeast-2

HOME-VPC 10.250.0.0/16
│
├─ HOME-PUBLIC-SBN-2A
│  10.250.1.0/24
│  ap-northeast-2a
│
│  ├─ Main EC2
│  │  ├─ React + Nginx :80
│  │  ├─ Spring Boot :9022
│  │  └─ MySQL :3306
│  │
│  ├─ ML EC2
│  │  └─ FastAPI :8000
│  │
│  └─ Passwordless EC2
│     └─ Passwordless X1280
│
└─ HOME-PUBLIC-SBN-2C
   10.250.2.0/24
   ap-northeast-2c
   └─ ALB Multi-AZ 구성용

Internet Gateway
└─ HOME-PUBLIC-RT
   └─ 0.0.0.0/0 → Internet Gateway

HOME-ALB
├─ HOME-PUBLIC-SBN-2A
├─ HOME-PUBLIC-SBN-2C
└─ HOME-ALB-TG :80 → Main EC2 :80

Route 53
├─ example.com → HOME-ALB
├─ www.example.com → HOME-ALB
└─ auth.example.com → Passwordless EC2 EIP

ACM
└─ example.com TLS 인증서

S3
└─ 서비스 업로드 파일 저장소
```

요청 흐름:

```text
사용자
→ HTTPS :443
→ HOME-ALB
→ HOME-ALB-TG
→ Main EC2 :80
→ React + Nginx

React/Nginx
→ /api Reverse Proxy
→ Spring Boot :9022

Spring Boot
→ MySQL :3306
→ ML EC2 Private IP :8000
→ Passwordless EC2
→ S3
```

---

# 2. 포트폴리오용 Terraform 파일 구조

```text
terraform/
├─ versions.tf
├─ providers.tf
├─ variables.tf
├─ locals.tf
├─ network.tf
├─ security.tf
├─ compute.tf
├─ dns.tf
├─ alb.tf
├─ s3.tf
├─ outputs.tf
└─ scripts/
   ├─ main-init.sh.tftpl
   ├─ ml-init.sh.tftpl
   └─ passwordless-init.sh.tftpl
```

중요:

```text
network.tf를 따로 실행
security.tf를 따로 실행
compute.tf를 따로 실행
X

terraform 폴더에서 terraform apply
→ 같은 폴더의 모든 .tf 파일을 하나의 Terraform 구성으로 읽음
O
```

---

# 3. 기본 설정

## 3-1. `versions.tf`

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
  }
}
```

---

## 3-2. `providers.tf`

```hcl
provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project   = "Rentversal"
      ManagedBy = "Terraform"
    }
  }
}

data "aws_ssm_parameter" "ubuntu_ami" {
  name = "/aws/service/canonical/ubuntu/server/26.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}
```

다른 계정 재현 가이드와 달리 다음 코드는 사용하지 않는다.

```text
rentversal-source
rentversal-target
provider "aws" { alias = "source" ... }
tf.example.com
Cross-account NS delegation
```

---

## 3-3. `variables.tf`

```hcl
variable "aws_region" {
  type    = string
  default = "ap-northeast-2"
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

variable "admin_cidr" {
  description = "관리자 SSH / Passwordless 관리자 접근 IP"
  type        = string
}

variable "s3_bucket_name" {
  description = "전세역전 서비스 업로드 파일 저장 Bucket"
  type        = string
}
```

---

## 3-4. `locals.tf`

```hcl
locals {
  service_domain = "example.com"
  www_domain     = "www.example.com"
  auth_domain    = "auth.example.com"

  common_tags = {
    Project     = "Rentversal"
    Environment = "Production"
  }
}

resource "random_password" "mysql_root" {
  length  = 24
  special = false
}
```

---

# 4. `network.tf` — VPC / Multi-AZ Public Subnet / Routing

## 실제 파일 코드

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

### 아키텍처 대응

```text
HOME-VPC
├─ HOME-PUBLIC-SBN-2A / ap-northeast-2a
└─ HOME-PUBLIC-SBN-2C / ap-northeast-2c

HOME-PUBLIC-RT
└─ 0.0.0.0/0 → Internet Gateway
```

---

## ★★★ PPT 캡처 추천 1

### 캡처 제목

```text
network.tf - VPC 및 Multi-AZ 네트워크 구성
```

### 그대로 복붙해서 캡처할 코드

```hcl
resource "aws_vpc" "home" {
  cidr_block           = "10.250.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = { Name = "HOME-VPC" }
}

resource "aws_subnet" "public_2a" {
  vpc_id                  = aws_vpc.home.id
  cidr_block              = "10.250.1.0/24"
  availability_zone       = "ap-northeast-2a"
  map_public_ip_on_launch = true

  tags = { Name = "HOME-PUBLIC-SBN-2A" }
}

// ... 일부 코드 생략 ...

resource "aws_subnet" "public_2c" {
  vpc_id                  = aws_vpc.home.id
  cidr_block              = "10.250.2.0/24"
  availability_zone       = "ap-northeast-2c"
  map_public_ip_on_launch = true

  tags = { Name = "HOME-PUBLIC-SBN-2C" }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.home.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.home.id
  }

  tags = { Name = "HOME-PUBLIC-RT" }
}
```

### 캡처 아래 설명

```text
VPC와 두 Availability Zone의 Public Subnet, Route Table을 코드로 정의해
ALB Multi-AZ 구성을 위한 네트워크 기반을 자동 구축했습니다.
```

### 발표할 때

```text
VPC 내부에 2A와 2C 두 Public Subnet을 구성했고,
ALB가 두 Availability Zone을 사용하도록 네트워크를 Terraform으로 정의했습니다.
```

---

# 5. `security.tf` — Security Group 간 최소 권한 통신

## 실제 파일 코드

```hcl
resource "aws_security_group" "alb" {
  name   = "HOME-ALB-SG"
  vpc_id = aws_vpc.home.id

  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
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

  tags = merge(local.common_tags, {
    Name = "HOME-ALB-SG"
  })
}

resource "aws_security_group" "main" {
  name   = "HOME-MAIN-EC2-SG"
  vpc_id = aws_vpc.home.id

  ingress {
    description     = "ALB to Nginx"
    from_port       = 80
    to_port         = 80
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(local.common_tags, {
    Name = "HOME-MAIN-EC2-SG"
  })
}

resource "aws_security_group" "ml" {
  name   = "ML-SG"
  vpc_id = aws_vpc.home.id

  ingress {
    description     = "Spring Boot to FastAPI"
    from_port       = 8000
    to_port         = 8000
    protocol        = "tcp"
    security_groups = [aws_security_group.main.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(local.common_tags, {
    Name = "ML-SG"
  })
}

resource "aws_security_group" "passwordless" {
  name   = "PASSWORDLESS-SG"
  vpc_id = aws_vpc.home.id

  ingress {
    description = "Passwordless Admin"
    from_port   = 8143
    to_port     = 8143
    protocol    = "tcp"
    cidr_blocks = [var.admin_cidr]
  }

  ingress {
    description     = "Spring to Passwordless API"
    from_port       = 11040
    to_port         = 11040
    protocol        = "tcp"
    security_groups = [aws_security_group.main.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(local.common_tags, {
    Name = "PASSWORDLESS-SG"
  })
}
```

핵심:

```text
Internet → ALB :80 / :443
ALB SG → Main EC2 :80
Main EC2 SG → ML EC2 :8000
Main EC2 SG → Passwordless :11040

Spring :9022
MySQL :3306
FastAPI :8000
→ 필요한 경로 외에는 인터넷에 직접 노출하지 않음
```

---

## ★★★ PPT 캡처 추천 2

### 캡처 제목

```text
security.tf - Security Group 간 최소 권한 통신 설정
```

### 그대로 복붙해서 캡처할 코드

```hcl
resource "aws_security_group" "main" {
  name   = "HOME-MAIN-EC2-SG"
  vpc_id = aws_vpc.home.id

  ingress {
    description     = "ALB to Nginx"
    from_port       = 80
    to_port         = 80
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }

  tags = { Name = "HOME-MAIN-EC2-SG" }
}

// ... 일부 코드 생략 ...

resource "aws_security_group" "ml" {
  name   = "ML-SG"
  vpc_id = aws_vpc.home.id

  ingress {
    description     = "Spring Boot to FastAPI"
    from_port       = 8000
    to_port         = 8000
    protocol        = "tcp"
    security_groups = [aws_security_group.main.id]
  }

  tags = { Name = "ML-SG" }
}
```

### 캡처 아래 설명

```text
Main EC2는 ALB Security Group에서 들어오는 HTTP 요청만 허용하고,
ML EC2의 FastAPI는 Main EC2 Security Group에서 오는 요청만 허용하도록 접근 범위를 제한했습니다.
```

### 발표할 때

```text
단순히 포트를 전체 공개하지 않고 Security Group 자체를 Source로 참조했습니다.
그래서 ALB에서 Main EC2로, Main EC2에서 ML EC2로 필요한 서비스 간 통신만 허용했습니다.
```

---

# 6. `compute.tf` — Main / ML / Passwordless EC2 자동 구축

## 실제 파일 코드

```hcl
resource "aws_instance" "main" {
  ami                    = data.aws_ssm_parameter.ubuntu_ami.value
  instance_type          = var.main_instance_type
  subnet_id              = aws_subnet.public_2a.id
  vpc_security_group_ids = [aws_security_group.main.id]

  user_data_replace_on_change = true

  user_data = templatefile("${path.module}/scripts/main-init.sh.tftpl", {
    mysql_root_password = YOUR_DB_ROOT_PASSWORD
  })

  root_block_device {
    volume_size           = 16
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }

  tags = merge(local.common_tags, {
    Name = "Main EC2"
  })
}

resource "aws_instance" "ml" {
  ami                    = data.aws_ssm_parameter.ubuntu_ami.value
  instance_type          = var.ml_instance_type
  subnet_id              = aws_subnet.public_2a.id
  vpc_security_group_ids = [aws_security_group.ml.id]

  user_data_replace_on_change = true

  user_data = templatefile("${path.module}/scripts/ml-init.sh.tftpl", {})

  root_block_device {
    volume_size           = 16
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }

  tags = merge(local.common_tags, {
    Name = "ML EC2"
  })
}

resource "aws_eip" "passwordless" {
  domain = "vpc"

  tags = merge(local.common_tags, {
    Name = "PASSWORDLESS-EIP"
  })
}

resource "aws_instance" "passwordless" {
  ami                    = data.aws_ssm_parameter.ubuntu_ami.value
  instance_type          = var.passwordless_instance_type
  subnet_id              = aws_subnet.public_2a.id
  vpc_security_group_ids = [aws_security_group.passwordless.id]

  user_data_replace_on_change = true

  user_data = templatefile(
    "${path.module}/scripts/passwordless-init.sh.tftpl",
    { auth_domain = local.auth_domain }
  )

  tags = merge(local.common_tags, {
    Name = "Passwordless EC2"
  })
}

resource "aws_eip_association" "passwordless" {
  allocation_id = aws_eip.passwordless.id
  instance_id   = aws_instance.passwordless.id
}
```

### 왜 `user_data`를 연결하는가

```text
Terraform
→ EC2 생성
→ EC2 첫 부팅
→ user_data 실행
→ Docker / Swap / MySQL 등 서버 초기 환경 자동 설정
```

---

## ★★★ PPT 캡처 추천 3

### 캡처 제목

```text
compute.tf - EC2 인스턴스 및 초기 환경 자동 구성
```

### 그대로 복붙해서 캡처할 코드

```hcl
resource "aws_instance" "main" {
  ami                    = data.aws_ssm_parameter.ubuntu_ami.value
  instance_type          = var.main_instance_type
  subnet_id              = aws_subnet.public_2a.id
  vpc_security_group_ids = [aws_security_group.main.id]

  user_data = templatefile(
    "${path.module}/scripts/main-init.sh.tftpl", {}
  )

  root_block_device {
    volume_size = 16
    volume_type = "gp3"
    encrypted   = true
  }

  tags = { Name = "Main EC2" }
}

// ... 일부 코드 생략 ...

resource "aws_instance" "ml" {
  ami                    = data.aws_ssm_parameter.ubuntu_ami.value
  instance_type          = var.ml_instance_type
  subnet_id              = aws_subnet.public_2a.id
  vpc_security_group_ids = [aws_security_group.ml.id]

  user_data = templatefile(
    "${path.module}/scripts/ml-init.sh.tftpl", {}
  )

  tags = { Name = "ML EC2" }
}
```

### 캡처 아래 설명

```text
Main EC2와 ML EC2를 동일한 네트워크 구조에 코드로 생성하고,
user_data Template을 연결해 Docker 등 서버 초기 환경까지 자동 구성했습니다.
```

### 발표할 때

```text
EC2만 생성하는 데서 끝나지 않고 user_data를 연결해서
새 인스턴스가 만들어졌을 때 Docker와 필요한 서버 환경이 자동으로 준비되도록 구성했습니다.
```

---

# 7. `scripts/main-init.sh.tftpl` — EC2 Bootstrap 예시

Terraform의 `user_data`가 실제로 실행하는 Script의 예시.

```bash
#!/usr/bin/env bash
set -euo pipefail

MYSQL_ROOT_PASSWORD="${mysql_root_password}"
export DEBIAN_FRONTEND=noninteractive

# 3GB Swap
fallocate -l 3G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
grep -q '^/swapfile ' /etc/fstab \
  || echo '/swapfile none swap sw 0 0' >> /etc/fstab

# Docker 설치
apt-get update
apt-get install -y ca-certificates curl
curl -fsSL https://get.docker.com | sh
systemctl enable --now docker
usermod -aG docker ubuntu

# MySQL 컨테이너
docker volume create mysql-data

docker run -d \
  --name mysql-db \
  -e MYSQL_ROOT_PASSWORD="$MYSQL_ROOT_PASSWORD" \
  -p 127.0.0.1:3306:3306 \
  -v mysql-data:/var/lib/mysql \
  --restart unless-stopped \
  mysql:8.0
```

> 실제 비밀번호는 코드에 하드코딩하지 않고 환경변수 또는 Secret으로 관리하는 구조를 사용한다.

---

## ★★ PPT 추가 후보

### 캡처 제목

```text
main-init.sh.tftpl - EC2 Bootstrap 자동화
```

### 캡처 아래 설명

```text
EC2 첫 부팅 시 Swap, Docker, MySQL 실행 환경을 자동 구성하도록
Terraform user_data와 Bootstrap Script를 연결했습니다.
```

Terraform 슬라이드에 코드가 이미 많다면 이 캡처는 생략해도 된다.

---

# 8. `dns.tf` — Route 53 / ACM / Passwordless DNS

다른 계정 실험용 Child Zone을 만들지 않고 실제 프로젝트 도메인 기준으로 작성한다.

## 실제 파일 코드

```hcl
resource "aws_route53_zone" "main" {
  name = local.service_domain

  tags = merge(local.common_tags, {
    Name = "example.com"
  })
}

resource "aws_acm_certificate" "main" {
  domain_name               = local.service_domain
  validation_method         = "DNS"
  subject_alternative_names = [local.www_domain]

  lifecycle {
    create_before_destroy = true
  }

  tags = local.common_tags
}

resource "aws_route53_record" "acm_validation" {
  for_each = {
    for option in aws_acm_certificate.main.domain_validation_options :
    option.domain_name => {
      name   = option.resource_record_name
      record = option.resource_record_value
      type   = option.resource_record_type
    }
  }

  zone_id = aws_route53_zone.main.zone_id
  name    = each.value.name
  type    = each.value.type
  ttl     = 60
  records = [each.value.record]
}

resource "aws_acm_certificate_validation" "main" {
  certificate_arn = aws_acm_certificate.main.arn

  validation_record_fqdns = [
    for record in aws_route53_record.acm_validation :
    record.fqdn
  ]
}

resource "aws_route53_record" "auth" {
  zone_id = aws_route53_zone.main.zone_id
  name    = local.auth_domain
  type    = "A"
  ttl     = 60
  records = [aws_eip.passwordless.public_ip]
}
```

---

## ★★★ PPT 캡처 추천 4

### 캡처 제목

```text
dns.tf - Route 53 및 ACM HTTPS 인증 자동화
```

### 그대로 복붙해서 캡처할 코드

```hcl
resource "aws_route53_zone" "main" {
  name = "example.com"
}

// ... 일부 코드 생략 ...

resource "aws_acm_certificate" "main" {
  domain_name               = "example.com"
  validation_method         = "DNS"
  subject_alternative_names = ["www.example.com"]

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_route53_record" "acm_validation" {
  for_each = {
    for option in aws_acm_certificate.main.domain_validation_options :
    option.domain_name => {
      name   = option.resource_record_name
      record = option.resource_record_value
      type   = option.resource_record_type
    }
  }

  zone_id = aws_route53_zone.main.zone_id
  name    = each.value.name
  type    = each.value.type
  records = [each.value.record]
}
```

### 캡처 아래 설명

```text
Route 53 Hosted Zone과 ACM 인증서를 Terraform으로 구성하고,
DNS Validation Record까지 코드로 연결해 HTTPS 인증 과정을 자동화했습니다.
```

---

# 9. `alb.tf` — ALB / Target Group / HTTP → HTTPS

## 실제 파일 코드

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

  tags = merge(local.common_tags, {
    Name = "HOME-ALB"
  })
}

resource "aws_lb_target_group" "home" {
  name     = "HOME-ALB-TG"
  port     = 80
  protocol = "HTTP"
  vpc_id   = aws_vpc.home.id

  health_check {
    path                = "/"
    protocol            = "HTTP"
    matcher             = "200-399"
    healthy_threshold   = 2
    unhealthy_threshold = 3
  }

  tags = merge(local.common_tags, {
    Name = "HOME-ALB-TG"
  })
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
  certificate_arn   = aws_acm_certificate_validation.main.certificate_arn

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.home.arn
  }
}

resource "aws_route53_record" "root" {
  zone_id = aws_route53_zone.main.zone_id
  name    = local.service_domain
  type    = "A"

  alias {
    name                   = aws_lb.home.dns_name
    zone_id                = aws_lb.home.zone_id
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "www" {
  zone_id = aws_route53_zone.main.zone_id
  name    = local.www_domain
  type    = "A"

  alias {
    name                   = aws_lb.home.dns_name
    zone_id                = aws_lb.home.zone_id
    evaluate_target_health = true
  }
}
```

요청 흐름:

```text
http://example.com
→ HOME-ALB :80
→ HTTP 301 Redirect
→ https://example.com :443
→ ACM
→ HOME-ALB-TG :80
→ Main EC2 :80
```

---

## ★★★ PPT 캡처 추천 5

### 캡처 제목

```text
alb.tf - Multi-AZ ALB 및 HTTPS 라우팅 구성
```

### 그대로 복붙해서 캡처할 코드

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
}

// ... 일부 코드 생략 ...

resource "aws_lb_target_group" "home" {
  name     = "HOME-ALB-TG"
  port     = 80
  protocol = "HTTP"
  vpc_id   = aws_vpc.home.id
}

resource "aws_lb_listener" "https" {
  load_balancer_arn = aws_lb.home.arn
  port              = 443
  protocol          = "HTTPS"
  certificate_arn   = aws_acm_certificate_validation.main.certificate_arn

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.home.arn
  }
}
```

### 캡처 아래 설명

```text
2A·2C 두 Public Subnet에 ALB를 연결해 Multi-AZ 구조를 구성하고,
ACM 인증서를 적용한 HTTPS 요청을 Target Group을 통해 Main EC2로 전달했습니다.
```

### 발표할 때

```text
ALB 자체는 두 Availability Zone에 걸쳐 구성하고,
실제 애플리케이션 요청은 Target Group을 통해 Main EC2의 Nginx 80번 포트로 전달했습니다.
```

---

# 10. `s3.tf` — 파일 저장소 및 백엔드 접근 권한

## 실제 파일 코드

```hcl
resource "aws_s3_bucket" "uploads" {
  bucket = var.s3_bucket_name

  tags = merge(local.common_tags, {
    Name = var.s3_bucket_name
  })
}

resource "aws_s3_bucket_ownership_controls" "uploads" {
  bucket = aws_s3_bucket.uploads.id

  rule {
    object_ownership = "BucketOwnerEnforced"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "uploads" {
  bucket = aws_s3_bucket.uploads.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_iam_user" "s3_uploader" {
  name = "rentversal-s3-uploader"
}

resource "aws_iam_user_policy" "s3_uploader" {
  name = "rentversal-s3-policy"
  user = aws_iam_user.s3_uploader.name

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject"
        ]
        Resource = "${aws_s3_bucket.uploads.arn}/*"
      },
      {
        Effect   = "Allow"
        Action   = ["s3:ListBucket"]
        Resource = aws_s3_bucket.uploads.arn
      }
    ]
  })
}
```

---

## ★★ PPT 캡처 추천 6

### 캡처 제목

```text
s3.tf - S3 파일 저장소 및 IAM 접근 권한 구성
```

### 그대로 복붙해서 캡처할 코드

```hcl
resource "aws_s3_bucket" "uploads" {
  bucket = var.s3_bucket_name

  tags = { Name = var.s3_bucket_name }
}

// ... 일부 코드 생략 ...

resource "aws_iam_user_policy" "s3_uploader" {
  name = "rentversal-s3-policy"
  user = aws_iam_user.s3_uploader.name

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = [
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject"
      ]
      Resource = "${aws_s3_bucket.uploads.arn}/*"
    }]
  })
}
```

### 캡처 아래 설명

```text
서비스 업로드 파일을 저장할 S3 Bucket과 백엔드 전용 IAM 권한을 코드로 정의해
파일 조회·업로드·삭제에 필요한 접근 범위를 관리했습니다.
```

---

# 11. `outputs.tf`

Terraform 적용 후 CI/CD와 서비스 설정에 필요한 결과를 확인하기 위한 Output.

```hcl
output "service_url" {
  value = "https://${local.service_domain}"
}

output "alb_dns_name" {
  value = aws_lb.home.dns_name
}

output "main_public_ip" {
  value = aws_instance.main.public_ip
}

output "ml_private_ip" {
  value = aws_instance.ml.private_ip
}

output "passwordless_eip" {
  value = aws_eip.passwordless.public_ip
}

output "s3_bucket_name" {
  value = aws_s3_bucket.uploads.bucket
}
```

---

# 12. Terraform 실행

작업 위치:

```text
ICT_Final_Project\terraform
```

최초 한 번:

```bash
terraform init
```

코드 정렬:

```bash
terraform fmt
```

문법 및 구성 확인:

```bash
terraform validate
```

실제 AWS와 비교:

```bash
terraform plan
```

인프라 구축:

```bash
terraform apply
```

핵심 개념:

```text
terraform apply
        ↓
현재 terraform 폴더의 모든 .tf 파일 읽음
        ↓
리소스 간 참조 관계 분석
        ↓
VPC → Subnet → Security Group → EC2 → ALB / DNS ...
필요 순서 자동 계산
        ↓
AWS 인프라 구축
```

---

# 13. PPT에서 어떤 캡처를 실제로 넣을 것인가

현재 PPT에는 Terraform 다음 장에 **AWS 전체 아키텍처 구조**가 별도로 있으므로
Terraform 슬라이드에서 모든 AWS 리소스를 코드로 반복해서 보여줄 필요는 없다.

## 추천 우선순위

| 우선순위 | 코드 | 추천도 | 이유 |
|---|---|---|---|
| 1 | `security.tf` | ★★★ | 단순 생성보다 SG-to-SG 접근 제어 설계를 보여줌 |
| 2 | `network.tf` | ★★★ | VPC + Multi-AZ Subnet이라는 전체 인프라 기반을 보여줌 |
| 3 | `alb.tf` | ★★★ | ALB, Multi-AZ, ACM, Target Group 연결이 핵심 인프라 설계임 |
| 4 | `compute.tf` | ★★★ | EC2 + user_data 자동화까지 보여줄 수 있음 |
| 5 | `dns.tf` | ★★★ | Route 53 + ACM 자동화를 보여줌 |
| 6 | `s3.tf` | ★★ | 중요하지만 위 코드보다 Terraform 난이도/대표성이 낮음 |
| 7 | `main-init.sh.tftpl` | ★★ | 서버 Bootstrap 자동화를 추가로 강조할 때 사용 |

---

# 14. 한 장만 사용할 경우

현재 PPT의 `AWS 설계 (Terraform)`을 **한 장만 유지한다면** 가장 추천하는 구성:

```text
왼쪽
security.tf - Security Group 간 최소 권한 통신 설정

오른쪽
alb.tf - Multi-AZ ALB 및 HTTPS 라우팅 구성

하단 요약
Terraform(IaC)을 활용해 AWS 리소스를 코드화하고,
서비스 간 최소 권한 통신과 Multi-AZ HTTPS 요청 구조를 자동 구축
```

이 조합을 추천하는 이유:

```text
network.tf
→ Terraform의 기본적인 VPC/Subnet 생성 코드에 가까움

security.tf
→ ALB SG → Main EC2 SG → ML SG라는
   프로젝트 고유 통신 설계가 드러남

alb.tf
→ 2A/2C Multi-AZ, ACM HTTPS, Target Group이라는
   실제 전세역전 아키텍처의 핵심 연결이 드러남
```

즉 **코드 난이도와 프로젝트 아키텍처 특성**을 보여주려면
`security.tf + alb.tf`가 한 장에서 가장 강하다.

---

# 15. 두 장을 사용할 수 있는 경우

## 1장 — 네트워크 / 보안

```text
network.tf - VPC 및 Multi-AZ 네트워크 구성
security.tf - Security Group 간 최소 권한 통신 설정
```

하단 설명:

```text
Terraform으로 VPC와 Multi-AZ Subnet을 구성하고,
Security Group 간 참조를 통해 서비스별 필요한 통신 경로만 허용
```

## 2장 — 서비스 진입점 / 자동화

```text
alb.tf - Multi-AZ ALB 및 HTTPS 라우팅 구성
compute.tf - EC2 인스턴스 및 초기 환경 자동 구성
```

하단 설명:

```text
ALB·ACM·Target Group을 통한 HTTPS 요청 흐름과
EC2 user_data 기반 서버 초기 환경 자동화를 Terraform으로 구성
```

---

# 16. PPT의 `AWS 설계 (Terraform)` 슬라이드에 넣을 문구

## 구현 내용

```text
1. VPC 및 Multi-AZ Public Subnet 구성
2. 서비스별 Security Group 접근 제어
3. Main / ML / Passwordless EC2 구성
4. ALB · Target Group · HTTPS Listener 구성
5. Route 53 · ACM 도메인 및 인증서 구성
6. S3 파일 저장 환경 및 IAM 권한 구성
7. EC2 user_data 기반 초기 환경 자동화
```

## 활용 기술

```text
Terraform
AWS VPC
AWS EC2
AWS ALB
AWS Route 53
AWS Certificate Manager
AWS S3
AWS IAM
```

---

# 17. 면접 / 발표용 Terraform 설명

### Terraform을 왜 사용했나?

```text
AWS Console에서 리소스를 하나씩 수동 설정하면
구성값을 다시 확인하거나 같은 환경을 재구축할 때 실수가 발생할 수 있습니다.

그래서 VPC, Subnet, Security Group, EC2, ALB 등의 인프라 구성을
Terraform 코드로 정의해 인프라 구조를 명확하게 관리하고
동일한 구성을 반복 구축할 수 있도록 했습니다.
```

### 여러 `.tf` 파일 중 무엇을 실행하나?

```text
각 .tf 파일을 개별 실행하는 것은 아닙니다.

terraform 폴더에서 terraform apply를 실행하면
Terraform이 같은 폴더의 모든 .tf 파일을 하나의 설정으로 읽고
리소스 간 의존관계를 분석해 필요한 순서대로 AWS 리소스를 생성합니다.
```

### Terraform과 CI/CD의 차이

```text
Terraform
→ AWS 인프라 자체를 구축
→ VPC / EC2 / ALB / Route 53 / S3 ...

GitHub Actions CI/CD
→ 그 인프라 위에 애플리케이션을 빌드·배포
→ React / Spring Boot / FastAPI Docker Image 배포
```

전체 흐름:

```text
Terraform
→ AWS 인프라 구축

GitHub Actions CI
→ Docker Image Build
→ Docker Hub Push

GitHub Actions CD
→ EC2 접속
→ 최신 Image Pull
→ Container 실행
```

---

# 18. 최종 정리

PPT에서 Terraform을 보여줄 때 중요한 것은
`.tf` 파일을 많이 보여주는 것이 아니라 **실제 프로젝트의 어려운 인프라 설계가 코드에 어떻게 표현됐는지** 보여주는 것이다.

최종 추천:

```text
가장 먼저 넣기
1. security.tf
2. alb.tf

공간이 더 있으면
3. network.tf
4. compute.tf

추가 설명용
5. dns.tf
6. s3.tf
7. main-init.sh.tftpl
```

그리고 PPT 코드 캡처는 반드시 다음 형식으로 통일한다.

```text
security.tf - Security Group 간 최소 권한 통신 설정
[코드 캡처]
[1~2줄 설명]
```

코드가 길면:

```hcl
// ... 일부 코드 생략 ...
```

을 사용하고 **한 캡처당 최대 약 40줄**을 유지한다.
