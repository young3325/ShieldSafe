# v1.0.0 · Validation scope / 검증 범위

No independent external security review has been completed. The publisher requires successful CI on the release commit and verification of the signed artifacts before publishing. The preparation results below are historical. See [Actions](https://github.com/young3325/ShieldSafe/actions) for commit-specific results.

외부 독립 보안 검토는 완료되지 않았습니다. 배포자는 해당 사실을 명시하고 최종 커밋의 CI와 공식 서명 검증 후 공개하기로 했습니다. 아래는 준비 단계의 검증 기록입니다. 커밋별 결과는 [Actions](https://github.com/young3325/ShieldSafe/actions)에서 확인하세요.

# v1.0.0 preparation · 정식 출시 준비 검증

Local Windows run with CPython 3.12.1 on the preparation branch. These are maintainer checks with synthetic data.
Windows에서 가상 데이터로 검증했습니다.

| Check / 항목 | Result / 결과 |
|---|---|
| Unit tests / 단위 테스트 | 63 passed, 2 skipped (hard link and symlink permissions), 0 failures |
| Cloud fixtures / 클라우드 예제 | 12/12 expected outcomes |
| Gitleaks 8.30.1 | No findings in six base commits and working files. Detection coverage is limited. |
| Gitleaks + OSV-Scanner 2.8.1 | Real binaries, synthetic local database. Two findings then zero. No live advisory scan. |
| Bandit 1.9.4 (skills and tools) | 0 high, 0 medium, 7 low. Five B404 imports, one B603 OpenSSH process and one B105 parser comma comparison. |
| actionlint | No diagnostics |
| Release rehearsal / 배포 예행연습 | Two archive tests. Extra files, altered artifacts and a signed RC in stable mode were rejected. A disposable copy with the Skill version set to 1.0.0 passed with a temporary key. |

[Reproduce the release checks](RELEASE.md). A temporary key tests the procedure only. No production credentials or hosted customer environments were used.
[검증 절차](RELEASE.md)를 참고하세요. 임시 키로 절차만 확인했고 운영 계정과 고객 환경은 검사하지 않았습니다.

---

# v1.0.0-rc.1 local candidate · 로컬 출시 후보

| Check / 항목 | Observed / 결과 |
|---|---|
| Windows CPython 3.11.18, 3.12.1, 3.13.18, 3.14.11 | 65 per interpreter, 63 passed, 2 skipped, 0 failed |
| Link checks / 링크 | Separate 3.12 hard-link test passed. Real symlink creation unavailable |
| Gitleaks 8.30.1 and OSV-Scanner 2.8.1 integration | Two findings and zero on the two synthetic runs |
| Bandit on Skill and builder | 0 high, 0 medium, 6 low (4 B404, 1 B603, 1 B105) |
| Skill format, actionlint | Passed locally for the Skill and all three workflows |
| Docker regression | 5 of 6 violations flagged, 1 violation and all 3 negative cases deferred |
| Cloud snapshot regression | 12/12 matched expectations, including 4 FAIL, 4 PASS, 3 NOT_VERIFIED, 1 REVIEW_REQUIRED |
| CycloneDX 1.6 | Official JSON schema including SPDX reference validated locally. File hashes checked against both archives |

The RC baseline example produced 7 PASS and 3 NOT_VERIFIED rows. Missing production and scanner evidence keeps the result INCOMPLETE. Two empty scanner reports alone still leave production unverified. A malformed report triggers exit 2.

시험판의 최소 점검 예제는 7건 통과, 3건 미확인입니다. 탐지 항목이 없는 보고서 두 개만 제출해도 운영 증빙이 없으면 미완료입니다. 잘못된 형식의 보고서에는 종료 코드 2를 반환합니다.

Each Windows run skipped two link creation tests. The real hard-link retry passed separately. Link metadata simulation passed. An actual symlink test, Linux/macOS execution, GitHub-hosted runs, independent security review and official signing remain open. No live customer systems were used.

Windows 네 환경에서 각각 2건 생략 후 하드 링크 거부는 별도 통과했습니다. 링크 메타데이터 모의 시험은 통과했습니다. 실제 심볼릭 링크 생성과 Linux·macOS, GitHub 호스팅 환경, 외부 감사, 공식 키 서명은 확인하지 못했습니다. 실제 고객 운영환경에는 접속하지 않았습니다.

Run `python -I -B tests/evaluate.py tests/cloud.json` to replay the synthetic cloud cases. The evaluator prints a SHA-256 digest of the exact input and a matrix. These cases were authored locally after the v0.9 cloud rules were frozen. They cover individual settings, not effective access. See [AWS](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html), [Azure](https://learn.microsoft.com/en-us/azure/storage/common/storage-require-secure-transfer) and [Google Cloud](https://cloud.google.com/storage/docs/public-access-prevention). Missing information and inherited policy are deliberate deferrals. No population accuracy estimate is warranted.

기존 클라우드 규칙을 유지한 채 새 합성 표본을 작성했습니다. 누락과 상속은 확인 보류로 분류합니다. 12건 일치는 실제 접근 권한의 안전성이나 전체 탐지율을 뜻하지 않습니다. 독립 평가는 [외부 검토 절차](CONTRIBUTING.md)를 따르세요.

## v0.9.0 validation · 검증 결과

Windows CPython 3.11.18, 3.12.1, 3.13.18, 3.14.11 each ran 63 tests with 61 passes and two skips due to hard-link and symlink creation restrictions. Run `python -I -B -m unittest discover -s tests -v`. Tests cover a substituted file, changed ZIPs, changed manifest, missing signature and wrong key. The signing rehearsal uses disposable keys. The preview has no official signature.

각 환경에서 61건 통과, 2건 생략, 실패 0건입니다. 하드 링크와 심볼릭 링크 생성 권한이 있는 환경에서 재검증해야 합니다. 파일 교체, ZIP 및 명세 변경, 서명 누락과 잘못된 키를 시험했습니다. 일회용 키로만 검증했으며 공식 서명은 없습니다.

Gitleaks 8.30.1 + OSV-Scanner 2.8.1 integration returned 2 and 0 findings on the two synthetic cases. Skill structure and actionlint checks passed. Bandit flagged six low issues in Skill scripts (four B404 imports, one B603 system OpenSSH call, one B105 comma token), zero medium or high. No rules suppressed. File metadata checks reduce exposure to changed files but cannot ensure atomic reads.

실제 도구 출력 연동, Skill 형식과 워크플로 문법을 확인했습니다. Bandit 낮음 6건은 외부 프로세스 모듈 가져오기 4건, 시스템 OpenSSH 호출 1건, 구문 분석기 쉼표 1건입니다. 파일 대조만으로 동시 변경 위험을 모두 제거할 수 없습니다.

## Docker comparison · Docker 비교

Nine reconstructed cases use labels from [Hadolint DL3002](https://raw.githubusercontent.com/hadolint/hadolint/master/test/Hadolint/Rule/DL3002Spec.hs). Run `python -I -B tests/benchmark.py` or add `--scripts PATH` for a trusted older scripts directory. We used these cases during development. This is a local regression comparison with external labels, without blind testing or independent review.

| Version | Violations flagged / 6 | Violations deferred | Nonviolations deferred / 3 | Median ms per 9 files, 25 batches |
|---|---:|---:|---:|---:|
| 0.8.0 | 4 | 2 | 3 | 75.062 |
| 0.9.0 | 5 | 1 | 3 | 81.384 |

The remaining violation concerns an earlier unrelated stage. ShieldSafe checks the final runtime user. Names alone cannot establish a numeric UID. Timing varies with load and excludes CLI startup. No general accuracy or false-positive rate is established.

공개 규칙의 판정 기준을 재구성해 개발 중 사용한 자체 평가입니다. 이전 단계에서 상속한 root를 추가로 탐지했습니다. 최종 실행 단계와 독립된 앞 단계의 위반 1건과 정상 표본 3건은 보류했습니다. 전체 정확도나 오탐률을 추정할 수 없습니다. 실행 시간은 시작 비용을 제외한 단일 환경 측정치입니다.

Before v1.0, independently assess unseen samples across modules, test on Linux and macOS with real links and client runtimes, and publish a verified publisher fingerprint and revocation process. v1.0 전에는 미공개 표본을 이용한 외부 평가, Linux·macOS와 실제 클라이언트 시험, 공식 키 지문 및 폐기 절차 공개가 필요합니다.

## v0.8.0 validation · 검증 결과

Windows Python 3.12.1. The 60-test suite passed 58 tests in the sandbox with two link tests skipped. The hard-link rejection test passed separately outside the sandbox. Creating a symbolic link was unavailable. The combined examples include expiry, scoped policies, bad inputs, deduplication, change tracking, HTML escaping and a test blocking subprocess and network use during default discovery.

Gitleaks 8.30.1 found no secrets in the Skill directory. Bandit 1.9.4 reported 0 high, 0 medium and 5 low severity findings. B404 flagged three imports, B603 flagged the explicit system OpenSSH verification call and B105 matched a parser token compared with a comma. No rules were suppressed. These results cover the reviewed copy only, with no independent penetration test or security certification.

총 60건 중 샌드박스 58건 통과, 하드 링크 거부 1건 별도 통과, 실제 심볼릭 링크 생성 1건 생략입니다. 비밀정보 탐지 0건, Bandit 낮음 5건을 검토했습니다. 자동 검토 시 네트워크와 외부 프로세스를 차단한 모의 테스트도 통과했습니다. 독립 보안 인증은 아닙니다.

## v0.7.0 validation · 검증 결과

Windows, Python 3.12.1. 51 tests passed and one Windows symlink test was skipped. Docker Compose 5.8.1 rendered the bundled YAML without starting containers. The JSON produced five matches and two unknowns because privileged and PID information were omitted. The inspect fixture is synthetic. No engine or live cloud accounts were available.

AWS fields were compared with the public Botocore S3 model and Google fields with the Cloud Storage v1 discovery schema. Six public Azure Get Properties examples were parsed. Five declared HTTPS-only false, one matched two fields and all missing fields remained unverified. These compatibility checks do not establish real account security. Existing Gitleaks and OSV-Scanner compatibility tests and actionlint passed.

Windows에서 51건 통과, 링크 생성 1건 생략입니다. 실제 Compose로 변환한 설정은 5건 일치, 특권 모드와 PID 정보 누락으로 2건 미확인이었습니다. AWS·Google은 공개 스키마 대조, Azure는 공식 응답 예시 6개로 확인했습니다. 실행 중인 컨테이너와 실제 클라우드 계정은 검사하지 않았습니다.

## v0.6.0 validation · 공개 전 검증

Windows Python 3.12.1, 44 tests passed, 1 symlink creation test skipped. Includes previous-version regressions and six new permission and provenance tests. A temporary OpenSSH signing key was used for a disposable Skill installation. File additions, deletions and edits were counted separately. A wrong source, untrusted key and modified manifest were rejected. This is not a publisher attestation for the download.

기존 테스트를 포함해 44건 통과, Windows 링크 생성 1건 생략입니다. 일회용 키와 임시 설치본으로 서명 및 변경 검증을 수행했습니다. 실제 배포자의 출처 인증과는 구분합니다. 계정별 설정이나 검사 결과는 배포본에 포함하지 않습니다.

## v0.5.0 validation · 공개 전 검증

Windows, Python 3.12.1. Local tests only. No customer projects, production credentials or model inference were used.

|Check / 항목|Observed / 확인 결과|
|---|---|
|GitHub Actions|actionlint 1.7.12 passed both workflows. Git Bash -n passed all three run blocks. No remote or local Linux distribution was available for a hosted or namespace run.|
|Claude Code 2.1.358|The local initialization control response included shield-safe.|
|Gemini CLI 0.74.1|skills list showed shield-safe enabled in a temporary user directory. Avoid duplicate .agents and .gemini installs.|
|Deep Code 0.8.1|ACP initialization succeeded. Session creation required authentication. Skill discovery unverified.|
|Hosted services|Mocked transport and provider responses only. No live account was available.|
|Offline tests|38 passed, 1 skipped because Windows symlink creation was unavailable. Link metadata checks passed.|

GitHub Actions 호스팅 실행과 Linux 격리는 검증하지 못했습니다. Claude Code와 Gemini CLI는 임시 설치본을 인식했습니다. Deep Code는 세션 인증 단계에서 중단했습니다. 실제 모델의 지시 수행과 고객 프로젝트, 운영 계정은 검증하지 않았습니다.

## Labelled fixtures · 합성 자료

|Suite|PASS|FAIL|REVIEW_REQUIRED|NOT_VERIFIED|Total|
|---|---:|---:|---:|---:|---:|
|6 local app layouts|18|3|7|14|42|
|6 hosted response profiles|18|5|10|9|42|
|Total|36|8|17|23|84|

All expected labels matched. For explicit policy decisions only, false positives = 0/36 expected passes and false negatives = 0/8 expected failures. The 40 deferred or unverifiable labels are excluded from these two rates. The fixtures exercise the implemented rules, are small and were developed with the implementation. These are regression results, not a field accuracy estimate. No independent benchmark or external application review was performed.

총 84개 판정이 예상과 일치했습니다. 정상 36건 중 오탐 0건, 위반 8건 중 미탐 0건입니다. 검토 필요와 확인 불가 40건은 두 비율에서 제외했습니다. 구현과 함께 만든 작은 합성 자료이며 실제 서비스에서의 탐지 성능을 추정할 수 없습니다.

```sh
python -I tests/test_profiles.py
python -I tests/test_hosted.py
python -I -m unittest discover -s tests -v
```
