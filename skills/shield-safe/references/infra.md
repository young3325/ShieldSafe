# Docker and cloud storage · Docker와 클라우드 저장소

Run the trusted infra.py with Python 3.11+ and a stable, regular UTF-8 file up to 8 MiB. No subprocess, network access, daemon, credential discovery or provider changes. Dockerfile uses plain text. Other modes accept strict JSON. Use the same --lang ko or --json options as other modules. Inspect one account or bucket per file and at most 256 services or containers. Match ordinal numbers to input order.

Python 3.11 이상에서 신뢰할 수 있는 infra.py로 변경 중이 아닌 일반 UTF-8 파일을 읽습니다. 파일당 최대 8 MiB입니다. Dockerfile은 텍스트, 나머지는 JSON입니다. 네트워크·데몬·외부 명령·자격증명에 접근하지 않습니다. 계정이나 버킷은 파일당 하나, 서비스·컨테이너는 최대 256개입니다. 결과 번호는 입력 순서입니다.

## Getting snapshots · 입력 준비

The following optional commands are for an authorized operator with existing trusted CLIs. They are never run by ShieldSafe. Use a restricted private directory outside source control. Replace placeholders and record the time, account, resource and context privately. CLI reads can contact a cloud provider or Docker daemon. Avoid sharing raw exports with an AI host. They can contain environment variables, credentials, mounts and resource identifiers. **Only render trusted Compose projects**. Compose can read files or resolve external resources during configuration. Prefer an export from the owner for unfamiliar projects.

아래는 권한을 가진 담당자가 기존 CLI로 직접 자료를 준비하는 선택 절차입니다. ShieldSafe는 이 명령을 실행하지 않습니다. 저장소 밖의 비공개 폴더를 사용하고 대상과 조회 시각을 별도로 기록하세요. 명령은 데몬이나 관리 API에 접속할 수 있습니다. 환경변수·토큰·경로가 담길 수 있으므로 원본을 채팅에 올리지 마세요. **신뢰하는 Compose 프로젝트만 변환하세요.** 설정 해석 중 외부 자료나 로컬 파일을 읽을 수 있습니다. 익숙하지 않은 프로젝트는 소유자가 제공한 내보내기 파일을 사용하세요.

Bash or PowerShell 7.4+ / 예시

```sh
docker compose -f compose.yaml config --format json --output private/compose.json
docker inspect --type container CONTAINER_NAME > private/inspect.json
aws s3api get-public-access-block --bucket BUCKET_NAME --output json > private/aws.json
az storage account show --resource-group RESOURCE_GROUP --name ACCOUNT_NAME --output json > private/azure.json
gcloud storage buckets describe gs://BUCKET_NAME --raw --format=json > private/gcs.json
```

## Policy · 판정 기준

|Mode|Selected fields / 주요 기준|
|---|---|
|dockerfile|Final FROM scratch or SHA-256 pin, last-stage USER, secret-like ARG/ENV names across stages. 최종 기반과 실행 UID, 전체 단계의 민감정보 관련 변수명|
|compose, inspect|Nonzero numeric UID, privileged off, read-only root filesystem, ALL capabilities dropped without additions, no-new-privileges, no host network/PID/IPC sharing, mounts. 숫자 UID, 특권·쓰기·추가 권한·호스트 공유·마운트 검토|
|aws|PublicAccessBlockConfiguration with BlockPublicAcls, IgnorePublicAcls, BlockPublicPolicy, RestrictPublicBuckets all true. 버킷 공개 차단 네 항목 모두 활성화|
|azure|HTTPS only, minimum TLS 1.2, anonymous blob access disabled and Shared Key reviewed. HTTPS 전용, TLS 1.2 이상, 익명 접근 비활성화, 공유 키 검토|
|gcs|iamConfiguration.publicAccessPrevention enforced, uniformBucketLevelAccess.enabled true. 공개 방지 상속은 상위 정책 확인 필요|

0 SNAPSHOT_MATCH means the selected fields match. 1 HOLD marks an explicit policy conflict. 2 means invalid or unsupported input. 3 INCOMPLETE means manual review or missing values. A policy conflict takes priority over gaps. Missing Compose fields are not treated as defaults. Named users require review. Scratch requires no registry digest. Multiline and heredoc Dockerfiles are deferred. No complete parser, image build, secret content inspection or dependency analysis is performed. The sample Dockerfile illustrates declarations only and is not a runnable image.

0은 선택 설정 일치, 1은 명시적 기준 위반, 2는 형식·입력 오류, 3은 검토 필요·확인 불가입니다. 위반과 누락이 함께 있으면 1입니다. Compose가 생략한 값은 추정하지 않습니다. 사용자명만 주어진 경우 직접 검토합니다. 여러 줄 명령이나 heredoc은 보류합니다. 예제 Dockerfile은 선언 검사용입니다. 완전한 구문 검사, 이미지 빌드, 비밀값 본문 검사, 패키지 분석은 수행하지 않습니다.

Storage findings describe configuration only. They do not establish public exposure or private access. Review org/account inheritance, IAM, resource policies, exceptions, object ACLs and snapshot freshness separately. No cloud compute or firewall review is included.

저장소 설정 하나로 실제 외부 공개 여부를 확정할 수 없습니다. 상위 정책, IAM, 예외, 객체 ACL과 자료 최신성을 별도로 확인하세요. 클라우드 VM과 방화벽은 이번 범위에 포함되지 않습니다.

[Dockerfile](https://docs.docker.com/reference/dockerfile/) · [Build secrets](https://docs.docker.com/reference/build-checks/secrets-used-in-arg-or-env/) · [Compose configuration](https://docs.docker.com/reference/cli/docker/compose/config/) · [Compose trust](https://docs.docker.com/compose/trust-model) · [AWS S3](https://docs.aws.amazon.com/cli/latest/reference/s3api/get-public-access-block.html) · [Azure Storage](https://learn.microsoft.com/en-us/rest/api/storagerp/storage-accounts/get-properties) · [Google Cloud Storage](https://docs.cloud.google.com/storage/docs/json_api/v1/buckets)
