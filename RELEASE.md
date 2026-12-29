# ShieldSafe v1.0.0-rc.1

**AI로 만든 프로젝트, 배포 전 최소 보안 점검**

소스 ZIP을 풀고 README가 있는 폴더에서 예제를 실행하세요. Python 3.11 이상이 필요합니다. 로컬 설정을 검토하고 준비하지 않은 비밀정보 검사, 의존성 검사, 운영 환경 증빙을 미확인으로 남깁니다.

```sh
python -I -B skills/shield-safe/scripts/audit.py examples/app --baseline --lang ko
```

**공식 서명이 없는 시험판입니다.** 예제의 종료 코드 3은 예상 결과입니다. 판정이 어렵거나 잘못된 항목을 가상 사례로 알려주세요. 민감한 보안 문제는 SECURITY.md의 비공개 경로로 신고하세요.

## Minimum security checks for AI-built apps

Extract the source ZIP, then run this example from its root with Python 3.11 or later.

```sh
python -I -B skills/shield-safe/scripts/audit.py examples/app --baseline --lang en
```

Expect exit code 3. Seven local settings match and three evidence sources are missing. Scanners do not run automatically. The Skill ZIP is for agent hosts. The two JSON files contain the CycloneDX inventory and release hashes.

**Unsigned pre-release.** Checksums alone cannot authenticate the publisher. Independent review is pending. Please share feedback using synthetic examples and report sensitive issues privately through SECURITY.md.
