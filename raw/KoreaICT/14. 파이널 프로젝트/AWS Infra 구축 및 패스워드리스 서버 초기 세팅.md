[[중간 프로젝트 cicd 및 배포 가이드]] 참고해서 작성함


#### \[1단계] AWS 구축 (VPC~EC2)
###### - 만들 것들 프리뷰
1. VPC          (네트워크 울타리)
2. 인터넷 게이트웨이 (인터넷 연결 통로)
3. 서브넷        (울타리 안 구역)  - 이번엔 1개면 충분함 RDS 안 쓰니까
4. 라우팅 테이블  (길 안내판)
5. 보안 그룹      (방화벽 - 어떤 문을 열지)
6. 키 페어       (서버 출입 열쇠)
7. EC2          (실제 서버 컴퓨터) - 여기에 다 들어감
8. 탄력적 IP     (고정 주소)


###### - AWS 콘솔 접속해서 로그인하기
(https://aws.amazon.com/ko/)


###### - 1. VPC (네트워크 울타리) (오른쪽 위 지역(Region)이 아시아 태평양(서울) ap-northeast-2인지 확인하기)
1) 개념
AWS 안에 "울타리 친 나만의 네트워크 공간"
앞으로 만들 EC2, RDS가 다 이 울타리 안에 들어감
집 짓기 전에 "땅 구획"부터 정하는 것

2) 실습
VPC 생성
VPC만
이름 태그 : HOME-VPC
IPv4 CIDR 블록 : IPv4 CIDR 수동 입력
IPv4 CIDR : 10.250.0.0/16

나머지는 기본 값 -> VPC 생성


###### - 2. 인터넷 게이트웨이 (인터넷 연결 통로)
1) 개념
VPC(울타리)는 기본적으로 바깥 인터넷이랑 단절되어 있음
인터넷 게이트웨이는 "울타리에 인터넷으로 통하는 대문을 다는 것"
이게 있어야 우리 서버가 인터넷에 연결됨

2) 실습
2-1) 생성
이름 태그: HOME-IGW
인터넷 게이트웨이 생성

2-2) VPC에 연결
작업 - VPC에 연결 - 사용 가능한 VPC (TEST-VPC) - 인터넷 게이트웨이 연결
상태 : Attached 확인


###### - 3. 서브넷 (울타리 안 구역)
1) 개념
VPC라는 큰 울타리 안을 더 잘게 나눈 "구역"
실제 서버(EC2)는 이 구역 안에 들어감
큰 땅(VPC)에 "여기다 집 지을게" 하고 표시한 구획

2) 실습
2-1)
서브넷 클릭 -> 서브넷 생성됨
VPC ID : HOME-VPC
서브넷 이름 : HOME-PUBLIC-SBN-2A
가용 영역 : 아시아 태평양(서울) / ap-northeast-2a
IPv4 서브넷 CIDR 블록 : 10.250.1.0/24 (VPC 범위(10.250.0.0/16) 안의 한 조각. 약 251개 IP를 쓸 수 있음)


###### - 4. 라우팅 테이블  (길 안내판)
1) 개념
라우팅 테이블은 "어디로 가려면 어느 문으로 나가라"는 길 안내판
지금은 서브넷을 만들어도 "인터넷 가려면 게이트웨이로 나가" 라는 안내가 없어서
만들어둔 대문(IGW)을 못 씀. 그 길을 연결해주는 단계

2) 실습
2-1) 생성
라우팅 테이블 클릭 → 라우팅 테이블 생성
이름 : HOME-PUBLIC-RT
VPC : HOME-VPC
-> 라우팅 테이블 생성

(인터넷 게이트웨이 연결)
작업 - 라우팅 편집 - 라우팅 추가
대상 : 0.0.0.0/0
타겟 : 인터넷 게이트웨이 → TEST-IGW 선택
->
0.0.0.0/0 = "모든 목적지(=인터넷 전체)". 즉 "인터넷 어디로든 가려면 TEST-IGW 대문으로 나가라"는 뜻

(서브넷 연결)
작업 - 서브넷 연결 편집 - TEST-PUBLIC-SBN-2A 체크 - 연결 저장


###### - 5. 보안 그룹 (방화벽 - 어떤 문을 열지)
1) 개념
서버로 들어오는 "문"을 어떤 것만 열어둘지 정하는 방화벽
기본적으로 모든 문이 잠겨 있어서, 우리가 쓸 문(포트)만 콕 집어 열어줘야함

2) 실습
보안 그룹 클릭 → 보안 그룹 생성
보안 그룹 이름: HOME-PUBLIC-SG-2A
설명: main security group
VPC: TEST-VPC 선택

인바운드 규칙(들어오는 문) 에서 **규칙 추가**를 눌러 아래 5개를 추가:

| 유형         |   포트 | 소스        | 무슨 문이냐                  |
| ---------- | ---: | --------- | ----------------------- |
| SSH        |   22 | 0.0.0.0/0 | 서버에 원격 접속(MobaXterm)할 문 |
| HTTP       |   80 | 0.0.0.0/0 | 웹사이트 접속 문 (프론트)         |
| HTTPS      |  443 | 0.0.0.0/0 | 보안 웹 접속 문               |
| 사용자 지정 TCP | 9022 | 0.0.0.0/0 | 백엔드(스프링)가 쓰는 문          |
| 사용자 지정 TCP | 3306 | 0.0.0.0/0 | MySQL DB                |

-> 보안 그룹 생성


###### - 6. 키 페어 (서버 출입 열쇠)
1) 개념
나중에 EC2 서버에 원격 접속할 때 쓰는 "열쇠 파일"
비밀번호 대신 이 열쇠로 서버에 들어감
.pem 파일 (만들 때 딱 한 번만 다운로드됨)
GitHub Secrets에서 이 파일 내용을 통째로 사용 -> 어디 저장했는지 기억하기

2) 실습
EC2 입력 → EC2 서비스로 이동
키 페어 -> 키 페어 생성
이름 : home-keypair
키 페어 유형 : RSA
프라이빗 키 파일 형식 : .pem
-> 키 페어 생성 -> 파일 저장


###### - 7. EC2 (실제 서버 컴퓨터)
1) 개념
지금까지 만든 울타리(VPC)·구역(서브넷)·방화벽(보안그룹) 안에 들어갈 실제 서버 컴퓨터
여기에 우리 도커 컨테이너(백엔드/프론트/MySQL)가 돌아감
진짜 서버를 켜는 것

2) 실습
EC2 - 인스턴스 - 인스턴스 시작
이름 : HOME-PUBLIC-EC2-2A
애플리케이션 및 OS 이미지(Amazon Machine Image) : ubuntu
키 페어 : test-keypair

네트워크 설정 (중요) - 편집 버튼 클릭
VPC : TEST-VPC
서브넷 : TEST-PUBLIC-SBN-2A
퍼블릭 IP 자동 할당 : 활성화 (꺼져 있으면 인터넷에서 서버에 접속을 못함)
방화벽(보안 그룹) : 기존 보안 그룹 선택 → TEST-PUBLIC-SG-2A

스토리지 구성 (저장 용량)
기본값(16GB)

-> 인스턴스 시작

3) 점검
EC2 콘솔 → 인스턴스 → 방금 만든 HOME-PUBLIC-EC2-2A 클릭 → 아래 세부 정보 탭에서:
상태 : 실행 중(running)
퍼블릭 IPv4 주소 : (예: 3.34.xxx.xxx) - 비어 있으면 안됨
VPC: HOME-VPC
서브넷: HOME-PUBLIC-SBN-2A
보안 그룹: HOME-PUBLIC-SG-2A


###### - 8. 탄력적 IP (고정 주소) (EC2에 연결돼 있을 때만 무료)
1) 개념
EC2의 퍼블릭 IP는 서버를 껐다 켜면 바뀜
주소가 자꾸 바뀌면 곤란함 (도메인 연결, 접속 설정이 다 틀어짐)
탄력적 IP는 "안 바뀌는 고정 주소"를 서버에 붙여주는 것

2) 실습
EC2 - 탄력적 IP
탄력적 IP 주소 할당 클릭 → 그대로 할당 클릭
작업 → 탄력적 IP 주소 연결
인스턴스: HOME-PUBLIC-EC2-2A 선택
프라이빗 IP: 자동으로 뜨는 거 선택
-> 연결

탄력적 IP 주소 : {MASKED}

연결되면 이 고정 IP가 서버 주소가 됨
나중에 5단계(GitHub Secrets의 EC2_HOST)랑 브라우저 접속에 사용하는 IP주소임



#### \[2단계] EC2에 Docker 설치
##### 1. MobaXterm 실행 + EC2 접속
1) Session - SSH
Remote host : {MASKED} (본인 탄력적 IP)
Specify username 체크 : ubuntu

###### - Advanced SSH settings 탭 클릭
Use private key 체크 → 폴더 아이콘 눌러서 test-keypair.pem 파일 선택
ok 클릭

\*\* 중요!!! 스왑 메모리 생성 \*\*
아래 코드 복붙해서 스왑메모리 3GB 생성하기

```shell
sudo swapoff /swapfile 2>/dev/null
sudo rm -f /swapfile
sudo fallocate -l 3G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

free -h
```


##### 2. EC2 서버 도커 설치
###### - 최신 상태 업데이트
sudo apt update

###### - Docker 설치
1) 도커를 받기 위한 기본 도구(인증서, 다운로드 도구 등) 설치
```shell
sudo apt install -y ca-certificates curl gnupg
```

2) 도커 공식 키 등록 (도커를 안전하게 받기 위한 공식 서명 키 등록) (진짜 도커임을 확인하는 용도)
```shell
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
```

3) 도커 저장소 추가 (도커를 어디서 받을지 주소 등록 및 목록 갱신)
```shell
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
```

4) 도커 설치
```shell
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

(설치 확인)
```shell
sudo docker --version
```

(sudo 없이 docker 쓰게 설정 (편의용))
```shell
sudo usermod -aG docker $USER
```


##### 3. MySQL 컨테이너 띄우기 (자동으로 MySQL 도커 이미지도 설치 됨)
```shell
sudo docker run -d \
  --name mysql-db \
  -e MYSQL_ROOT_PASSWORD='YOUR_DB_ROOT_PASSWORD' \
  -e MYSQL_DATABASE=rentversal \
  -p 3306:3306 \
  --restart unless-stopped \
  mysql:8.0
```

(설명)
docker run -d : 컨테이너를 백그라운드로 실행 (-d = 뒤에서 조용히 돌기)
--name mysql-db : 컨테이너 이름을 mysql-db로 (나중에 이 이름으로 접속)
-e MYSQL_ROOT_PASSWORD=YOUR_DB_ROOT_PASSWORD : DB 비밀번호 설정 → 이거 메모! 5단계에서 씀 (root)
-e MYSQL_DATABASE=coffee : rentversal라는 빈 DB를 자동 생성 (우리 프로젝트 DB 이름)
-p 3306:3306 : 외부 3306 포트 ↔ 컨테이너 3306 포트 연결
--restart unless-stopped : 서버 재부팅돼도 자동으로 다시 켜짐
mysql:8.0 : MySQL 8.0 이미지 사용 (없으면 자동 다운로드) (도커 이미지)

(확인용)
sudo docker ps


##### 4. MySQL 컨테이너 잘 돌아가는지 확인용
1)  MySQL 컨테이너 안으로 들어가기
```sql
sudo docker exec -it mysql-db mysql -u root -p
```
-> 비밀번호 입력 (root)

2) SQL 프롬프트가 뜨면 입력
```sql
show databases;
```
-> wls 데이터베이스 목록이 나오면 성공

3) 확인하고 나가기
```sql
exit;
```



#### \[3단계] GitHub Secrets 등록
##### 1. GitHub Secrets에 사용하는 정보들 정리
EC2 서버 IP (탄력적 IP) : 
DB 비밀번호 : 
DB 이름 : 
DB 사용자 : 
Docker Hub 백엔드 저장소 : 
키페어 파일 : (위치 기억)


##### 2. 입력하기
1) GitHub 리파지토리 접속 -> Settings -> Secrets and variables -> Actions
-> New repository secret 버튼으로 하나씩 추가하기

아래 내용만 교체

| Name            | Secret                 |
| --------------- | ---------------------- |
| EC2_HOST        | {EC2 탄력적 IP}           |
| EC2_KEY         | {keypair.pem 내용 전체}    |


#### \[4단계] 파일을 넣을 로컬 파일 수정
##### 1. pom.xml — S3 SDK 의존성 추가
backend_semi/pom.xml의 \<dependencies> 안에 추가하고 Maven 새로고침하기
(로컬 단계에선 안 쓰지만 미리 넣어두면 S3 전환 때 안 건드려도 됨)

- 코드 추가
```xml
<!-- AWS S3 SDK v2 (파일을 S3에 업로드/삭제) -->
<dependency>
    <groupId>software.amazon.awssdk</groupId>
    <artifactId>s3</artifactId>
    <version>2.46.5</version>
</dependency>
```
##### 2. application.properties — 파일/S3 설정 추가
backend_semi/src/main/resources/application.properties 맨 아래에 추가.
핵심은 S3_ACCESS_KEY의 기본값이 비어있다(:})는 것
로컬에선 환경변수를 안 주니까 빈 값 → 로컬 모드.\
배포 서버에선 GitHub Secrets로 키를 주입 → S3 모드.

C드라이브에 /upload/files 경로에 폴더 생성하기 (로컬 저장 폴더)

- 코드 추가
```java
# ===== 파일 업로드 설정 =====
# 로컬 저장 폴더 (서버에선 환경변수로 덮어씀)
file.upload-dir=${FILE_UPLOAD_DIR:C:/upload/files}
# 브라우저 접근 경로 접두사
file.access-prefix=/files

# 멀티파트 용량 제한 (기본 1MB라 일반 파일엔 너무 작음)
spring.servlet.multipart.max-file-size=100MB
spring.servlet.multipart.max-request-size=100MB

# ===== AWS S3 설정 (로컬 땐 키가 비어있어서 로컬 모드로 동작) =====
# 키가 채워지면 자동으로 S3 모드로 전환됨
cloud.aws.s3.bucket=${S3_BUCKET:}
cloud.aws.region=${S3_REGION:ap-northeast-2}
cloud.aws.credentials.access-key=${S3_ACCESS_KEY:}
cloud.aws.credentials.secret-key=${S3_SECRET_KEY:}
```


##### 3. FileService.java — 새로 생성 (이거 하나가 핵심) (이해하기 어려움)
(backend_semi/src/main/java/com/backend_semi/service/FileService.java)
로컬/S3 분기를 이 안에서 if 하나로 처리해. 컨트롤러는 이게 로컬인지 S3인지 몰라도 됨.
- 코드 작성
```java
package com.backend_semi.service;

import jakarta.annotation.PostConstruct;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.DeleteObjectRequest;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;

import java.io.File;
import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.UUID;

@Service
public class FileService {

    // ===== 로컬 저장용 =====
    @Value("${file.upload-dir}")
    private String uploadDir;        // 실제 저장 폴더
    @Value("${file.access-prefix}")
    private String accessPrefix;     // 브라우저 접근 경로 (/files)

    // ===== S3용 (키가 비어있으면 로컬 모드) =====
    @Value("${cloud.aws.s3.bucket:}")
    private String bucket;
    @Value("${cloud.aws.region:}")
    private String region;
    @Value("${cloud.aws.credentials.access-key:}")
    private String accessKey;
    @Value("${cloud.aws.credentials.secret-key:}")
    private String secretKey;

    // 환경변수로 만들어진 S3 클라이언트
    private S3Client s3Client;

    // 액세스 키가 있을 때만 S3 클라이언트를 미리 만들어둠
    @PostConstruct
    public void init() {
        if (isS3Mode()) {
            AwsBasicCredentials credentials = AwsBasicCredentials.create(accessKey, secretKey);
            this.s3Client = S3Client.builder()
                    .region(Region.of(region))
                    .credentialsProvider(StaticCredentialsProvider.create(credentials))
                    .build();
            System.out.println("[FileService] S3 모드로 동작합니다. bucket=" + bucket);
        } else {
            System.out.println("[FileService] 로컬 모드로 동작합니다. dir=" + uploadDir);
        }
    }

    // 키가 채워져 있으면 S3 모드, 비어있으면 로컬 모드
    // 위에 init() 함수에서 사용
    private boolean isS3Mode() {
        return accessKey != null && !accessKey.isBlank();
    }

    // 파일 저장 → 접근 가능한 URL(또는 경로) 반환
    public String upload(MultipartFile file) {
        if (file == null || file.isEmpty()) {
            throw new IllegalArgumentException("업로드할 파일이 없습니다.");
        }

        // 원본 확장자 추출 (ex : report.pdf → .pdf)
        String original = file.getOriginalFilename();
        String ext = "";
        if (original != null && original.contains(".")) {
            ext = original.substring(original.lastIndexOf("."));
        }

        // 겹치지 않는 파일명 (시간 + 랜덤 + 확장자)
        String time = LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyyMMddHHmmss"));
        String savedName = "file_" + time + "_" + UUID.randomUUID().toString().substring(0, 8) + ext;

        if (isS3Mode()) {
            // ----- S3 업로드 -----
            // 원본 파일명을 다운로드 시 보여줄 이름으로 사용 (한글 안전하게 인코딩)
            String downloadName = (original != null && !original.isBlank()) ? original : savedName;
            String encodedName = URLEncoder.encode(downloadName, StandardCharsets.UTF_8)
                    .replaceAll("\\+", "%20");

            try {
                PutObjectRequest request = PutObjectRequest.builder()
                        .bucket(bucket)
                        .key(savedName)
                        .contentType(file.getContentType())
                        // 브라우저가 열지 말고 무조건 다운로드하게 강제 (한글 파일명 유지)
                        .contentDisposition("attachment; filename*=UTF-8''" + encodedName)
                        .build();
                s3Client.putObject(request, RequestBody.fromBytes(file.getBytes()));
            } catch (IOException e) {
                throw new RuntimeException("S3 업로드 실패: " + e.getMessage(), e);
            }
            return "https://" + bucket + ".s3." + region + ".amazonaws.com/" + savedName;
            
        } else {
            // ----- 로컬 저장 -----
            File dir = new File(uploadDir);
            if (!dir.exists()) {
                dir.mkdirs();
            }
            try {
                file.transferTo(new File(dir, savedName));
            } catch (IOException e) {
                throw new RuntimeException("파일 저장 실패: " + e.getMessage(), e);
            }
            // 브라우저 접근 경로 반환 (/files/file_xxx.pdf)
            return accessPrefix + "/" + savedName;
        }
    }

    // 파일 삭제 (URL이든 파일명이든 받아서 처리)
    public void delete(String fileUrlOrName) {
        if (fileUrlOrName == null || fileUrlOrName.isBlank()) {
            return;
        }
        // 마지막 / 뒤가 파일명(=S3 키)
        String fileName = fileUrlOrName.substring(fileUrlOrName.lastIndexOf("/") + 1);

        if (isS3Mode()) {
            try {
                s3Client.deleteObject(DeleteObjectRequest.builder()
                        .bucket(bucket)
                        .key(fileName)
                        .build());
            } catch (Exception e) {
                System.out.println("S3 파일 삭제 실패: " + e.getMessage());
            }
        } else {
            File target = new File(uploadDir, fileName);
            if (target.exists()) {
                target.delete();
            }
        }
    }
}
```



#### \# 아직 함수를 사용하는 파일을 만들지는 않았지만 대략적으로 이런식으로 사용함
##### 4. NoticeController.java — createNotice를 multipart로 수정
1) 기존 createNotice 메서드만 고치면 됨.
@RequestBody(JSON) → @RequestPart(파일 + 데이터)로 바꾸는 게 핵심.

- 기존 코드
```java
@PostMapping
public ResponseEntity<Long> createNotice(
        Authentication authentication,
        @RequestBody NoticeRequestDto request
) {
    String loginId = (String) authentication.getDetails();
    Long noticeId = noticeService.createNotice(loginId, request);
    return ResponseEntity.ok(noticeId);
}

- 수정한 코드 (수정도 동일하게 multipart로 바꿔야함)
// consumes 명시: multipart로 받음 (데이터 + 파일)
@PostMapping(consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
public ResponseEntity<Long> createNotice(
        Authentication authentication,
        // 공지 데이터(JSON 문자열) — 프론트가 "data"라는 파트로 보냄
        @RequestPart("data") NoticeRequestDto request,
        // 첨부파일 — 없을 수도 있으니 required = false
        @RequestPart(value = "file", required = false) MultipartFile file
) {
    String loginId = (String) authentication.getDetails();
    Long noticeId = noticeService.createNotice(loginId, request, file);
    return ResponseEntity.ok(noticeId);
}
```


2) updateNotice (코드 수정)
- 코드 수정
```java
@PutMapping(value = "/{noticeId}", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
public ResponseEntity<Void> updateNotice(
        Authentication authentication,
        @PathVariable Long noticeId,
        @RequestPart("data") NoticeRequestDto request,
        @RequestPart(value = "file", required = false) MultipartFile file
){
    String loginId = (String) authentication.getDetails();
    noticeService.updateNotice(loginId, noticeId, request, file);
    return ResponseEntity.ok().build();
}
```


##### 5. NoticeService.java — 파일 받아서 업로드 후 URL 저장
FileService 주입받고, createNotice/updateNotice 시그니처에 MultipartFile file을 추가해서 처리.
1) 먼저 필드에 주입 추가
@RequiredArgsConstructor를 쓰고 있으면 final 필드만 추가하면 자동 주입됨
안 쓰면 생성자에 추가해야 함

- 코드 추가
```java
private final FileService fileService;
```


2) createNotice (파일 있으면 올리고 URL을 request에 세팅)
- 코드 수정
```java
@Transactional
public Long createNotice(String loginId, NoticeRequestDto request, MultipartFile file) {
	Member member = memberRepository.findByLoginId(loginId)
			.orElseThrow(() -> new IllegalArgumentException("회원을 찾을 수 없습니다!"));

	if (member.getRole() != Role.ADMIN) {
		throw new IllegalArgumentException("관리자만 공지사항을 작성할 수 있습니다!");
	}

	NoticeCategory noticeCategory = noticeCategoryRepository.findById(request.getNoticeCategoryId())
			.orElseThrow(() -> new IllegalArgumentException("공지사항 카테고리를 찾을 수 없습니다!"));

	// 파일이 있으면 업로드하고 URL을 attachmentUrl로 세팅
	String attachmentUrl = null;
	if (file != null && !file.isEmpty()) {
		attachmentUrl = fileService.upload(file);
	}

	Notice notice = new Notice(
			noticeCategory,        // ← 카테고리를 먼저
			member,                // ← 멤버를 두 번째
			request.getTitle(),
			request.getContents(),
			attachmentUrl
	);

	Notice saved = noticeRepository.save(notice);
	return saved.getNoticeId();
}
```


3) updateNotice 수정 — 새 파일 오면 기존 파일 삭제 후 교체:

- 코드 수정
```java
@Transactional
public void updateNotice(String loginId, Long noticeId, NoticeRequestDto request, MultipartFile file) {
    Member member = memberRepository.findByLoginId(loginId)
            .orElseThrow(() -> new IllegalArgumentException("회원을 찾을 수 없습니다!"));

    if (member.getRole() != Role.ADMIN) {
        throw new IllegalArgumentException("관리자만 공지사항을 수정할 수 있습니다!");
    }

    Notice notice = noticeRepository.findById(noticeId)
            .orElseThrow(() -> new IllegalArgumentException("공지사항을 찾을 수 없습니다!"));

    NoticeCategory noticeCategory = noticeCategoryRepository.findById(request.getNoticeCategoryId())
            .orElseThrow(() -> new IllegalArgumentException("공지사항 카테고리를 찾을 수 없습니다!"));

    // 첨부파일 처리
    String attachmentUrl = request.getAttachmentUrl(); // 기존 값 유지 (변경 없으면)
    if (file != null && !file.isEmpty()) {
        // 새 파일이 왔으면 기존 파일 삭제 후 교체
        fileService.delete(notice.getAttachmentUrl());
        attachmentUrl = fileService.upload(file);
    }

    notice.updateNotice(
            noticeCategory,
            request.getTitle(),
            request.getContents(),
            attachmentUrl
    );
}
```


4) deleteNotice 안에서 noticeRepository.delete(notice); 직전에 코드 추가

- 코드 추가 (공지사항 삭제시 실제 로컬에서 파일 삭제되게 하기 - S3에서는 삭제 안됨)
```java
// 공지사항 삭제되면 해당 파일도 로컬에서 삭제됨
// S3에서는 삭제 안됨
fileService.delete(notice.getAttachmentUrl());
```


##### 7. SecurityConfig 확인
/api/files/\*\*나 파일 서빙 경로(/files/\*\*)가 인증에 막히지 않는지 확인
공지 작성은 관리자 인증이 필요하지만(이건 컨트롤러에서 authentication으로 처리)
첨부파일 다운로드(/files/\*\*)는 비회원도 볼 수 있어야 해서 permitAll()에 넣어줌

- 코드 추가 ( .requestMatchers("/api/members/login").permitAll() 밑에 추가 )
```java
.requestMatchers("/files/**").permitAll()
```


##### 8. NoticeContents.tsx — 파일 선택 + multipart 전송
"첨부파일 URL" 텍스트칸을 파일 선택으로 바꾸고, 제출 때 FormData로 보내기

- 코드 추가
1) state 추가 (다른 useState 근처)
```typescript
// 선택한 파일 객체 (아직 안 올림, 제출 때 같이 보냄)
const [selectedFile, setSelectedFile] = useState<File | null>(null);
```

2) 파일 선택 핸들러 (handleSubmit 함수 위에 추가)
```typescript
// 파일 선택 핸들러
const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
  const file = event.target.files?.[0] ?? null;
  setSelectedFile(file);
};
```

3) handleSubmit 수정
(JSON 대신 FormData로. 공지 데이터는 data 파트에 JSON Blob으로, 파일은 file 파트로)
(복붙하기)
```typescript
// 수정 (JSON 대신 FormData로. 공지 데이터는 data 파트에 JSON Blob으로, 파일은 file 파트로)
const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
  event.preventDefault();

  if (!formData.title.trim()) {
    alert("제목을 입력해 주세요.");
    return;
  }
  if (!formData.contents.trim()) {
    alert("내용을 입력해 주세요.");
    return;
  }

  // 공지 데이터 (attachmentUrl은 백엔드가 파일 보고 채우므로 안 넣어도 됨)
  const noticeData = {
    noticeCategoryId: formData.noticeCategoryId,
    title: formData.title,
    contents: formData.contents,
    // 수정 시 기존 첨부 유지용으로 현재 값 함께 보냄
    attachmentUrl:
      formData.attachmentUrl?.trim() === "" ? null : formData.attachmentUrl,
  };

  // multipart 조립
  const body = new FormData();
  // 공지 데이터는 JSON 문자열을 Blob(application/json)으로 — @RequestPart("data")와 매칭
  body.append(
    "data",
    new Blob([JSON.stringify(noticeData)], { type: "application/json" })
  );
  // 파일이 선택됐으면 추가 (@RequestPart("file")과 매칭)
  if (selectedFile) {
    body.append("file", selectedFile);
  }

  try {
    if (formMode === "create") {
      // Content-Type 헤더는 직접 지정하지 말 것! (axios가 boundary 포함해 자동 설정)
      await customAxios.post("/api/notices", body);

      setFormMode("none");
      setEditingNotice(null);
      setSelectedFile(null);
      await fetchNotices();
      alert("공지사항이 등록되었습니다.");
    }

    if (formMode === "edit" && editingNotice) {
      await customAxios.put(`/api/notices/${editingNotice.noticeId}`, body);

      alert("공지사항이 수정되었습니다.");
      setFormMode("none");
      setEditingNotice(null);
      setSelectedFile(null);
      await fetchNotices();
    }
  } catch (error) {
    console.error(error);
    alert("공지사항 저장 중 오류가 발생했습니다.");
  }
};
```


4) 폼의 "첨부파일 URL" 입력칸을 파일 선택으로 교체
- 기존 코드
```typescript
<label>
  첨부파일 URL
  <input
	type="text"
	name="attachmentUrl"
	value={formData.attachmentUrl}
	onChange={handleChange}
	placeholder="첨부파일 URL을 입력하세요."
  />
</label>
```

- 기존 코드를 아래 코드로 전체 교체
```typescript
<label>
  첨부파일
  <input type="file" onChange={handleFileChange} />
</label>

{selectedFile && (
  <p className="notice-upload-hint">선택됨: {selectedFile.name}</p>
)}

{/* 수정 모드일 때 기존 첨부파일 표시 */}
{formMode === "edit" && formData.attachmentUrl && !selectedFile && (
  <p className="notice-upload-hint">
    현재 첨부:{" "}
    <a href={formData.attachmentUrl} target="_blank" rel="noreferrer">
      파일 열기
    </a>
  </p>
)}
```


5) 첨부파일 다운로드 버튼 수정
- 기존 코드
```typescript
{notice.attachmentUrl && (
<a
  className="notice-item-attachment"
  href={notice.attachmentUrl}
  target="_blank"
  rel="noreferrer"
>
  첨부파일 열기
</a>
)}
```

- 수정한 코드 복붙
```typescript
{notice.attachmentUrl && (
<a
  className="notice-item-attachment"
  href={notice.attachmentUrl}
  download
>
  첨부파일 다운로드
</a>
)}
```







#### \[5단계] 이미지 S3로 전환
- 순서
① S3 버킷 생성 (AWS 콘솔)
② IAM 사용자 생성 + 액세스 키 발급 (백엔드가 S3에 업로드할 권한)
③ 로컬 테스트
④ GitHub Secrets에 S3 정보 추가 (버킷명, 키, 리전)
⑤ cd.yml에 환경변수 추가 + 배포
⑥ 배포해보기 (Push)
##### 1. S3 버킷 생성
1) 생성
S3 입력 -> S3 서비스 -> 버킷 만들기

AWS 리전 (코드 및 GitHub Secrets에 사용됨) : 아시아 태평양(서울) ap-northeast-2 (EC2랑 맞춤)
버킷 네임스페이스 : 글로벌 네임스페이스
버킷 이름 (코드 및 GitHub Secrets에 사용됨) : {MASKED}
객체 소유권 : ACL 비활성화됨

이 버킷의 퍼블릭 액세스 차단 설정 - 모든 퍼블릭 엑세스 차단 체크 해제 (나중에 읽기만 허가 해줄예정)
-> "현재 설정으로 인해 이 버킷과 그 안에 포함된 객체가 퍼블릭 상태가 될 수 있음을 알고 있습니다." 체크

버킷 버전 관리 : 비활성화
암호화 유형 : Amazon S3 관리형 키(SSE-S3)를 사용한 서버 측 암호화
버킷 키 : 활성화

-> 버킷 만들기

2) 버킷 공개 읽기 설정 (버킷 정책 설정)
생성한 버킷 클릭 - 권한 탭 - 버킷 정책 (섹션) -> 편집 클릭
JSON 문 복붙하기 -> 변경 사항 저장
- 코드 복붙
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::home-rentversal-bucket/*"
    }
  ]
}
```

(설명)
"Effect": "Allow" — 허용한다
"Principal": "\*" — 누구에게? \*는 "전 세계 누구나"
"Action": "s3:GetObject" — 무슨 동작을? 객체 읽기만. (PutObject=업로드, DeleteObject=삭제는 여기 없으니 공개 안 됨)
"Resource": "arn:...:coffee-shop-images-hyeonmin/\*" — 어느 대상에? 이 버킷 안의 /\* = 모든 객체.
끝의 /\*가 핵심. 이게 없으면 버킷 자체만 가리키고 안쪽 파일들엔 적용 안됨


##### 2. IAM 사용자 생성 + 액세스 키 발급 (백엔드가 S3에 업로드할 권한)
1) 개념
###### - IAM 사용자(IAM User)
AWS 안에 만드는 "프로그램용 계정".
사람이 로그인하는 계정이 아니라, 백엔드 프로그램이 쓸 전용 신분

이 사용자에게 \*\*"내 버킷 하나에만, 업로드/삭제/읽기만 가능"\*\*한 권한을 줌
최소 권한 원칙 - 혹시 키가 유출돼도 딱 이 버킷만 영향받고, 다른 AWS 리소스(EC2 등)는 못 건드리게 됨

2) 실습
IAM 입력 → IAM 서비스 이동
사용자(Users) → 사용자 생성(Create user)
사용자 이름 : project-s3-uploader -> 다음
권한 설정 : 직접 정책 연결
(우리 버킷 하나에만 적용되는 커스텀 정책 만들기)

2-1) 정책 생성
정책 생성 클릭 -> 권한 지정 (JSON) : 기본내용 다 지우고 다음의 JSON 넣기
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "CoffeeBucketAccess",
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:DeleteObject",
        "s3:GetObject"
      ],
      "Resource": "arn:aws:s3:::home-rentversal-bucket/*"
    }
  ]
}
```

(설명)
s3:PutObject — 업로드 (백엔드가 상품 이미지 올릴 때)
s3:DeleteObject — 삭제 (상품 지우거나 이미지 교체할 때)
s3:GetObject — 읽기 (혹시 백엔드가 직접 읽을 일이 있을 때 대비)
Resource의 끝 /* — 이 버킷 안의 객체들에만 적용.
다른 버킷이나 다른 AWS 서비스는 손도 못 댐. 이게 최소 권한의 핵심

-> 다음 -> 정책 이름 입력 : project-s3-policy -> 정책 생성 클릭


2-2) 정책 적용해서 IAM 생성
아까 사용자를 생성하던 탭으로 돌아와서 권한 정책 새로고침 후 만들어둔 정책인
project-s3-policy 검색해서 체크 후 다음 -> 사용자 생성


2-3) 엑세스 키 2개 발급
2-3-1) 개념
이게 백엔드가 S3 창고에 들어갈 실제 열쇠.
두 개가 한 쌍으로 나옴:
액세스 키 ID (Access Key ID) — 아이디 같은 거. 좀 공개돼도 덜 위험
비밀 액세스 키 (Secret Access Key) — 비밀번호 같은 거. 딱 한 번만 보여주고 다신 안 보여줌

2-3-2) 실습
IAM -> IAM 사용자 -> 생성한 사용자 (project-s3-uploader) 클릭 -> 보안 자격 증명 탭 클릭
액세스 키 (섹션) -> 액세스 키 만들기 -> 사용 사례 : 기타 -> 설명 태그 : project backend s3 (선택 사항)
-> 액세스 키 만들기
액세스 키 (GitHub Secrets에 사용됨) : 
비밀 액세스 키 (GitHub Secrets에 사용됨) : 




##### 4. GitHub Secrets에 S3 정보 추가 (버킷명, 키, 리전)
GitHub Secrets에 S3 정보 4개 추가
properties에서 쓴 환경변수 이름
(S3_BUCKET, S3_REGION, S3_ACCESS_KEY, S3_SECRET_KEY)이랑 정확히 똑같이 맞춰야함
대소문자 하나라도 다르면 주입이 안됨

S3_BUCKET : 
S3_REGION : ap-northeast-2
S3_ACCESS_KEY : 
S3_SECRET_KEY : 


##### 5. cd.yml에 환경변수 추가 + 배포
(백엔드 요소여서 Spring_cd.yml 수정)
(추가 사항)
```yml
              -e S3_BUCKET="${{ secrets.S3_BUCKET }}" \
              -e S3_REGION="${{ secrets.S3_REGION }}" \
              -e S3_ACCESS_KEY="${{ secrets.S3_ACCESS_KEY }}" \
              -e S3_SECRET_KEY="${{ secrets.S3_SECRET_KEY }}" \
```

(전체 코드)
```yml
name: Spring CD - Deploy to EC2
# CI 워크플로우("Spring CI - Build and Push")가 성공적으로 끝나면 자동 실행
on:
  workflow_run:
    workflows: ["Spring CI - Build and Push"]
    types:
      - completed
jobs:
  deploy:
    runs-on: ubuntu-latest
    # CI가 성공(success)했을 때만 배포 진행
    if: ${{ github.event.workflow_run.conclusion == 'success' }}
    steps:
      # EC2에 SSH 접속해서 배포 명령 실행
      - name: Deploy to EC2
        uses: appleboy/ssh-action@v1.0.3
        with:
          host: ${{ secrets.EC2_HOST }}
          username: ubuntu
          key: ${{ secrets.EC2_KEY }}
          script: |
            # 1. Docker Hub 로그인
            echo "${{ secrets.DOCKER_PASSWORD }}" | sudo docker login -u "${{ secrets.DOCKER_USERNAME }}" --password-stdin
            # 2. 최신 이미지 받기
            sudo docker pull "${{ secrets.BACKEND_IMAGE }}"
            # 3. 기존 백엔드 컨테이너 삭제 (없으면 그냥 넘어감)
            sudo docker rm -f backend-app || true
            # 4. 새 백엔드 컨테이너 실행
            #    --network host: EC2 네트워크 공유 → localhost:3306으로 mysql-db에 연결
            sudo docker run -d \
              --name backend-app \
              --network host \
              --restart unless-stopped \
              -e DB_URL="${{ secrets.DB_URL }}" \
              -e DB_USERNAME="${{ secrets.DB_USERNAME }}" \
              -e DB_PASSWORD="${{ secrets.DB_PASSWORD }}" \
              -e JWT_PRIVATE_KEY="${{ secrets.JWT_PRIVATE_KEY }}" \
              -e JWT_PUBLIC_KEY="${{ secrets.JWT_PUBLIC_KEY }}" \
              -e S3_BUCKET="${{ secrets.S3_BUCKET }}" \
              -e S3_REGION="${{ secrets.S3_REGION }}" \
              -e S3_ACCESS_KEY="${{ secrets.S3_ACCESS_KEY }}" \
              -e S3_SECRET_KEY="${{ secrets.S3_SECRET_KEY }}" \
              "${{ secrets.BACKEND_IMAGE }}"
            # 5. 안 쓰는 옛날 이미지 정리
            sudo docker image prune -f
```




#### \[6단계] 도메인 설정 (로드 밸런싱까지)
- 순서
도메인 신청 -> 호스팅 영역 생성 -> 네임서버 취득 -> 가비아에 네임 서버 연동
-> 인증서 생성 -> 도메인에 대한 CNAME 레코드 추가 -> 호스팅 영역 (CNAME 레코드 확인)
-> 인증서 (상태 컬럼에 '발급됨') -> 대상 그룹 생성 -> ALB용 보안 그룹 생성 -> 서브넷 생성 ->  로드밸런서 생성 -> A 레코드 2개 연결


##### 1. 가비아 접속 (https://www.gabia.com/)
도메인 신청되어있음
- 도메인 구입한 상태에서 확인하기
My가비아 - (구입한 도메인) 관리 - 네임서버에 설정으로 나중에 서버 관리할 수 있음

- 도메인 신청된 상태
호스팅 영역 안의 메인 서버와 도메인 서버를 연결해줘야 함

호스팅 영역 생성시 레코드가 생기는데 그 레코드의 값/트래픽 라우팅 대상이라는 서버가 나옴
이 값을 가비아의 도메인 서버와 연결해주면 됨

레코드 : 도메인 이름과 ip주소 사이의 연결정보를 저장하고 있는 단위 (DB에서 row(행)과 비슷한 개념?)


##### 2. 호스팅 영역 생성
AWS - Route 53 - Route 53 대시보드 (DNS 관리 - 호스팅 영역 생성)
도메인 이름 : 내가 가비아에서 생성한 도메인의 이름 ({MASKED})
-> 호스팅 영역 생성


##### 3. 네임서버 취득
1) 이름서버 (NS(Name Server))
네임서버의 4개 값/트래픽 라우팅 대상을 가비아의 도메인의 네임서버에 입력함
->


2) SOA : 메타 데이터를 가지고 있는 것


##### 4. 가비아에 네임 서버 연동
가비아의 도메인 관리에 네임서버 설정에 AWS 호스팅 영역의 레코드의 NS인 4개의 네임서버 주소를 입력하기
-> 소유자 인증 후 적용


##### 5. 인증서 생성
(AWS -  AWS Certificate Manager)
1) 인증서 요청 (다음)
2) 도메인 이름 : {MASKED}
3) 이 인증서에 다른 이름 추가 (도메인) : \*.{MASKED} (www같은거 도메인 앞에 붙어도 인증서로 보호하겠다는 의미)
-> 요청


##### 6. 도메인에 대한 CNAME 레코드 추가
(AWS -  AWS Certificate Manager)
생성한 인증서 클릭 -> Route 53에서 레코드 생성 - 레코드 생성


##### 7. 호스팅 영역 (CNAME 레코드 확인)
(AWS - Route 53)
호스팅 영역 -> 생성한 호스팅 영역 클릭
인증서 레코드 하나 추가 된 것 확인하기
(추가 된)레코드 이름 : 


##### 8. 인증서 (상태 컬럼에 '발급됨')
(AWS -  AWS Certificate Manager)
인증서 나열 - 인증서가 상태가 '발급됨'인 것 확인


##### 9. 대상 그룹 (Target Group) 생성
1) 개념
ALB가 트래픽을 "어디로 넘길지" 정해둔 목록
ALB는 문 앞에서 요청을 받기만 하고, 실제 일은 EC2가 함
받은 요청을 이 EC2한테 넘겨라! 라고 ALB에게 알려주는 명단이 대상 그룹

지금 EC2가 nginx(80번 포트)로 받고있음
따라서 대상 그룹도 80번 포트를 가리켜야 함
ALB가 HTTPS(443)로 받아서 EC2의 80(nginx)으로 넘기는 구조

2) 실습
AWS 콘솔 -> EC2 -> 왼쪽 메뉴 아래쪽 로드 밸런싱
-> 대상 그룹(Target Groups) -> 대상 그룹 생성(Create target group) 클릭

대상 유형 : 인스턴스
대상 그룹 이름 : HOME-ALB-TG
프로토콜 : HTTP
포트 : 80 (nginx 때문에)
VPC : HOME-VPC
프로토콜 버전 : HTTP1
-> 다음

대상 등록 :
사용 가능한 인스턴스 : HOME-PUBLIC-EC2-2A 체크
-> 포트가 80인지 확인
아래에 보류 중인 것으로 포함(Include as pending below) 클릭
하단에 EC2가 추가된 거 확인
-> 다음 클릭
-> 대상 그룹 생성 클릭


##### 10. ALB용 보안 그룹 생성
AWS 콘솔 → VPC → 왼쪽 메뉴 보안 그룹(Security Groups) → 보안 그룹 생성
(또는 EC2 → 네트워크 및 보안 → 보안 그룹에서 만들어도 같음)

보안 그룹 이름: HOME-ALB-SG (노트는 EDU-ALB-SG)
설명: ALB security group (영문으로, 한글 넣으면 가끔 에러남)
VPC: HOME-VPC

인바운드 규칙(들어오는 문) — 규칙 추가로 2개:
HTTP - 80 - 0.0.0.0/0
HTTPS - 443 - 0.0.0.0/0

보안 그룹 생성 클릭


##### 11. 서브넷 생성
1) 개념
로드 밸런서를 생성하기 위해서는 서브넷이 최소 2개 필요함

2) 실습
2-1) 서브넷 생성
AWS 콘솔 → VPC → 왼쪽 메뉴 서브넷(Subnets) → 서브넷 생성

VPC ID : HOME-VPC
서브넷 이름 : HOME-PUBLIC-SBN-2C
가용 영역 : 아시아 태평양(서울) / ap-northeast-2c
IPv4 서브넷 CIDR 블록 : 10.250.2.0/24 (2A 서브넷이 10.250.1.0/24 였어서 겹치지 않게 설정)

2-2) 라우팅 테이블에 연결
(VPC - 라우팅 테이블)
HOME-PUBLIC-RT 선택  -> 서브넷 연결 편집 -> HOME-PUBLIC-SBN-2C 체크 후 연결 저장


##### 12. 로드밸런서 생성
EC2 → 왼쪽 메뉴 로드 밸런싱 → 로드밸런서(Load Balancers) → 로드 밸런서 생성
종류 선택 화면에서 Application Load Balancer → 생성(Create)

로드 밸런서 이름 : HOME-ALB
체계(Scheme) 인터넷 경계(Internet-facing) ← 손님이 인터넷에서 접속하니까
IP 주소 유형 : IPv4 (기본값)
VPC : HOME-VPC

가용 영역 및 서브넷 :
ap-northeast-2a 체크 → 서브넷 TEST-PUBLIC-SBN-2A 선택
ap-northeast-2c 체크 → 서브넷 TEST-PUBLIC-SBN-2C 선택

보안 그룹 : HOME-ALB-SG

리스너 및 라우팅
프로토콜 : HTTP / 포트 : 80
라우팅 액션 : URL로 리디렉션 / URL로 리디렉션 : URI 부분 : 프로토콜(HTTPS) / 포트(443)

리스너 추가
프로토콜 : HTTPS / 포트 : 443
기본 작업 : 사전 라우팅 액션 : 사전 라우팅 작업 없음 체크
라우팅 액션 : 대상 그룹으로 전달
대상 그룹 : HOME-ALB-SG

보안 리스너 설정
기본 SSL/TLS 서버 인증서 : 인증서 소스 : ACM에서
인증서(ACM에서) : {MASKED}

-> 로드 밸런서 생성
로드 밸런서 상태가 "활성"이 될때까지 기다리기


##### 13. A 레코드 2개 연결
AWS 콘솔 → Route 53 → 호스팅 영역 → 생성한 호스팅 클릭
레코드 생성(Create record) 클릭

1) 레코드 1 - 기본
레코드 이름 : 비워두기({MASKED} 자체를 의미)
레코드 유형 : A - IPv4 주소 및 일부 AWS 리소스로 트래픽 라우팅
별칭 : 토글 체크해서 켜기
트래픽 라우팅 대상 : Application/Classic Load Balancer에 대한 별칭
아시아 태평양(서울)
dualstack.YOUR_ALB_DNS_NAME

-> 다른 레코드 추가 (레코드 2 생성)
2) 레코드 2 - www
레코드 이름 : www 입력
레코드 유형 : A
별칭 : 토클 체크해서 켜기
트래픽 라우팅 대상 : Application/Classic Load Balancer에 대한 별칭
아시아 태평양(서울)
dualstack.YOUR_ALB_DNS_NAME
-> 레코드 생성
-> 상태 : INSYNC 확인


** CorsConfig.java 코드 수정
- 코드 원본
```java
configuration.setAllowedOrigins(List.of(
		"http://localhost:5173",
		"http://127.0.0.1:5173"
));
```

- 코드 수정
```java
configuration.setAllowedOrigins(List.of(  
        "http://localhost:5173",  
        "http://127.0.0.1:5173",  
  
        // 도메인 주소 추가  
        "https://example.com",
        "https://*.example.com"
));
```

-> 수정후 다시 푸쉬하고 웹페이지 확인해보기








# \[준비] 새 EC2 + 패스워드리스 서버 설치
#### \# 0-1. EC2 생성 (보안그룹 포트 오픈)
##### 0. 보안그룹 생성
(AWS - EC2 - 보안 그룹 - 보안 그룹 생성)
보안 그룹 이름 : PASSWORDLESS-SG
설명 : security for Passwordless
VPC : HOME-VPC (생성한 VPC 이용)
인바운드 규칙 :

| 유형         | 포트    | 소스                     | 용도                         |
| ---------- | ----- | ---------------------- | -------------------------- |
| SSH        | 22    | 내 IP(0.0.0.0/0으로 해도 됨) | MobaXterm 접속               |
| HTTP       | 80    | 0.0.0.0/0              | SSL 인증서 발급(Let's Encrypt)용 |
| HTTPS      | 443   | 0.0.0.0/0              | (예비)                       |
| 사용자 지정 TCP | 8143  | 0.0.0.0/0              | 관리자 페이지                    |
| 사용자 지정 TCP | 8080  | 0.0.0.0/0              | Auth 서버                    |
| 사용자 지정 TCP | 11040 | 0.0.0.0/0              | REST 호출 (백엔드→인증서버)         |
| 사용자 지정 TCP | 12010 | 0.0.0.0/0              | User Connection            |
| 사용자 지정 TCP | 15010 | 0.0.0.0/0              | Push(웹소켓)                  |
| 사용자 지정 TCP | 8443  | 0.0.0.0/0              | HTTPS(인증서버 내부)             |


##### 1. EC2 인스턴스 생성
(AWS - EC2 - 인스턴스 - 인스턴스 시작)
이름 : PASSWORDLESS-EC2
Amazon Machine Image(AMI) : Ubuntu Server 26.04 LTS (HVM), SSD Volume Type
인스턴스 유형 : t3.small (디폴트인 t3.micro보다 1GB 큼)
키 페어 : home-keypair (기존 키페어 중복사용해도 괜찮음)
네트워크 설정 - 편집 버튼 클릭 :
VPC : HOME-VPC (기존 VPC)
서브넷 : HOME-PUBLIC-SBN-2A (기존 생성된 서브넷 이용)
퍼블릭 IP 자동 할당 : 활성화
방화벽(보안 그룹) : 기본 보안 그룹 선택 : PASSWORDLESS-SG (방금 생성한 보안그룹 선택)
스토리지 구성 : 16GiB


##### 2. 탄력적 IP 연결
(AWS - EC2 - 탄력적 IP)
1) 탄력적 IP 주소 할당 - 할당
2) 생성된 탄력적 IP 선택 - 작업 - 탄력적 IP 주소 연결
인스턴스 : PASSWORDLESS-EC2
프라이빗 IP 주소 : 자동 생성되는 것 선택
-> 연결 버튼 클릭


##### 3. MobaXterm으로 방금 만든 패스워드리스 서버 접속 확인
Session - SSH :
Remote host : EC2에 연결한 탄력적 IP 주소 입력
Username : ubuntu

Advanced SSH settings :
Use private key 체크, test-keypair.pem 넣기


##### 4. 연결 성공
세션 생성하고 맨 밑에 (
ubuntu@ip-10-250-1-101:~$ 같이 나오면 성공
)



#### \# 0-2. Docker 설치
(실습때는 Rocky Linux라서 dnf를 썼지만 이건 Ubuntu라서 apt 방식 사용)
##### 1. 패키지 목록 최신화
```shell
sudo apt update
```


##### 2. 도커 설치 위한 기본 도구(인증서, 다운로드 도구) 설치
```shell
sudo apt install -y ca-certificates curl gnupg
```


##### 3. 도커 공식 GPG 키 등록 (도커를 안전하게 받기 위한 공식 서명 키 등록, 진짜 도커임을 확인하는 용도)
```shell
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
```


##### 4. 도커 저장소 추가 및 목록 갱신 (도커를 어디서 받을지 주소 등록 및 목록 갱신)
```shell
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
```


##### 5. 도커 설치
```shell
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

5-1 sudo 없이 docker 쓰게 설정 (편의용) (재접속 필요)
```shell
sudo usermod -aG docker $USER
```


##### 6. 도커 설치 확인
```shell
sudo docker --version
```



#### \# 0-3. 도메인 DNS 연결 (auth.{MASKED} → 탄력적 IP)
컨테이너 실행시 -e DOMAIN=auth.{MASKED}로 도메인을 박아서 띄울 예정
그 전에 도메인이 이 서버를 가리키게 만들어야 함

##### 1. 탄력적 IP 확인


##### 2. Route 53에서 A 레코드 추가
(AWS - Route 53 - 호스팅 영역 -  (생성한 호스팅 영역 선택))
레코드 생성 :
레코드 이름 : auth
레코드 유형 : A
값 : (생성한 EC2 인스턴스에 연결된 탄력적 IP 주소 값)
레코드 생성하기


##### 3. 확인하기
(MobaXterm 터미널)
nslookup auth.example.com (입력)
-> 결과 맨 아래 Address: 에 내 탄력적 IP가 나오면 성공





#### \# 0-4. 패스워드리스 컨테이너 실행 (-e DOMAIN=auth.{MASKED})
(1.RockyLinux_PasswordlessServer_Docker_Setting.txt 파일에서 약간 변형)
- 변경점
1) -e DOMAIN= → 사설 IP가 아니라 auth.{MASKED} (우리 도메인)
2) Ubuntu라서 dnf 대신 이미 Docker 설치돼 있으니 바로 실행


##### 1. 도커 네트워크 생성
1) 개념
도커 컨테이너는 각각 격리된 작은 가상 컴퓨터처럼 동작함
기본적으로 서로 분리되어 있어서 서로 다른 컨테이너를 직접 부르기 어려움
이때 도커 네트워크를 만들어서 컨테이너를 이 네트워크에 연결해놓으면
같은 네트워크에 속한 컨테이너끼리는 이름만으로 서로를 찾아서 통신이 가능해짐
패스워드리스는 컨테이너가 1개여도 그 컨테이너 안에 서버3개 + 내장 DB가 있어서
지금 당장 도커 네트워크는 필요없지만 표준 설치 절차가 이렇고 나중에 확장을 쉽게 하기 위해서 설치함

2) 실습
sudo docker network create some-network
(확인) (목록에 some-network 확인)
sudo docker network ls


##### 2. 패스워드리스 도커 컨테이너 실행 (도커 이미지도 자동 다운로드)
(확인 사항 : --network some-network \ 그리고 -e DOMAIN=auth.{MASKED} \)
```shell
sudo docker run -d --name server \
--network some-network \
--restart always \
--cpus=1 \
--cpuset-cpus="0" \
--cpu-shares=1024 \
--memory=1g \
--memory-swap=2g \
-e DOMAIN=auth.example.com \
-e USE_SSL=false \
-v auth-settings:/opt/x1280/tomcat/conf/passwordless \
-v auth-logs:/opt/x1280/tomcat/logs \
-v user-connection-logs:/opt/x1280/connector/logs \
-v push-request-logs:/opt/x1280/pushConnector/logs \
-v config:/etc/opt/x1280 \
-v database:/var/lib/mysql \
-p 8006:8005 \
-p 8080:8080 \
-p 8180:8180 \
-p 8143:8143 \
-p 8443:8443 \
-p 11040:11040 \
-p 12010:12010 \
-p 15010:15010 \
dualauth/passwordless-x1280-single:latest
```

(코드 설명) (패스해도 됨)
(설명) 패스워드리스 컨테이너 실행 명령어 한 줄씩 의미

```shell
sudo docker run -d --name server \
```
  → docker run : 컨테이너를 새로 만들어서 실행해라
  → -d : 백그라운드(detached)로 실행 (터미널 안 잡아먹고 뒤에서 조용히 돌게)
  → --name server : 이 컨테이너의 이름을 'server'로 지정 (나중에 docker ps/stop 등에서 이 이름으로 부름)

```shell
--network some-network \
```
  → 위에서 만든 'some-network' 가상 통신망에 이 컨테이너를 연결


```shell
--restart always \
```
  → 컨테이너가 꺼지거나 서버(EC2)가 재부팅돼도 자동으로 다시 켜라


```shell
--cpus=1 \
```
  → 이 컨테이너가 쓸 수 있는 CPU를 최대 1코어로 제한


```shell
--cpuset-cpus="0" \
```
  → 여러 CPU 코어 중 0번 코어만 사용하도록 고정 (특정 코어에 묶어둠)


```shell
--cpu-shares=1024 \
```
  → CPU 경쟁이 생겼을 때의 우선순위 가중치 (1024는 기본값. 다른 컨테이너와 비교한 상대적 몫)


```shell
--memory=1g \
```
  → 이 컨테이너가 쓸 수 있는 RAM(물리 메모리)을 최대 1GB로 제한


```shell
--memory-swap=2g \
```
  → 메모리+스왑 합쳐서 최대 2GB까지 허용 (물리 1GB 다 쓰면 나머지 1GB는 디스크 스왑으로)


```shell
-e DOMAIN=auth.{MASKED} \
```
  → 환경변수(-e) 설정. 이 인증서버의 도메인을 알려줌
  → 패스워드리스가 이 값을 자기 주소로 인식함 (실습 때는 사설IP였지만 우리는 도메인 사용)


```shell
-e USE_SSL=false \
```
  → 환경변수. SSL(https)을 안 쓰고 http로 띄우라는 설정 (나중에 인증서 적용하면 바꿀 예정)


```shell
-v auth-settings:/opt/x1280/tomcat/conf/passwordless \
```
  → 볼륨(-v) 연결. 'auth-settings'라는 도커 저장공간을 컨테이너 안의 설정 폴더와 연결
  → 볼륨을 쓰면 컨테이너를 지워도 데이터(설정)가 보존됨 (setting.ap 등)


```shell
-v auth-logs:/opt/x1280/tomcat/logs \
```
  → Auth 서버 로그를 'auth-logs' 볼륨에 보관


```shell
-v user-connection-logs:/opt/x1280/connector/logs \
```
  → User Connection 서버 로그 보관용 볼륨


```shell
-v push-request-logs:/opt/x1280/pushConnector/logs \
```
  → Push 서버 로그 보관용 볼륨


```shell
-v config:/etc/opt/x1280 \
```
  → 인증서버 전반 설정(config) 보관용 볼륨


```shell
-v database:/var/lib/mysql \
```
  → 컨테이너 내장 MySQL의 데이터를 'database' 볼륨에 보관
  → 이게 있어서 컨테이너 재시작해도 등록한 사용자/서버키 데이터가 안 날아감


```shell
-p 8006:8005 \
```
  → 포트 연결(-p). \[호스트(EC2)포트]:\[컨테이너내부포트]
  → EC2의 8006으로 들어온 요청을 컨테이너 안 8005로 넘김 (Tomcat 종료포트)


```shell
-p 8080:8080 \
```
  → Auth 서버(HTTP) 포트


```shell
-p 8180:8180 \
```
  → 내부 통신용 포트


```shell
-p 8143:8143 \
```
  → 관리자 페이지(HTTPS) 포트 ← 우리가 admin/admin으로 접속하는 곳


```shell
-p 8443:8443 \
```
  → HTTPS 포트


```shell
-p 11040:11040 \
```
  → REST API 포트 ← 백엔드(Spring)가 isAp/getSp 등을 호출하는 핵심 포트


```shell
-p 12010:12010 \
```
  → User Connection 서버 포트


```shell
-p 15010:15010 \
```
  → Push 서버(웹소켓) 포트 ← 모바일 승인 결과 실시간 수신용


```shell
dualauth/passwordless-x1280-single:latest
```
  → 사용할 도커 이미지 이름:태그
  → DualAuth가 만든 패스워드리스 X1280 통합 이미지의 최신(latest) 버전
  → 이 이미지 안에 Auth/Connection/Push 서버 3종 + Tomcat + MySQL이 다 들어있음

(확인)
1) 도커 확인
sudo docker ps

2) 웹페이지 확인 (관리자 페이지)
이 사이트는 https로 들어와야 연결이 되는데
아직 (-e USE_SSL=false \) ssl로 안띄우게 해놓아서 Bad Request가 뜸

2-1) 도메인으로
http:\//auth.example.com:8143

2-2) 탄력적 IP로
http:\//{MASKED}:8143



