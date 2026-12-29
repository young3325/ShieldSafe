# v1.0.0 release rehearsal · 정식 출시 예행연습

Use a clean reviewed checkout, Python 3.11+, OpenSSH and a new output folder. Stop at any error.
검토한 깨끗한 소스에서 새 출력 폴더를 사용하세요. 하나라도 실패하면 중단하세요.

```sh
python -I -B -m unittest discover -s tests -v
python -I -B tests/check_build.py
python -I -B tools/build.py dist/rehearsal
python -I -B tools/preflight.py rehearse dist/rehearsal
```

Rehearsal compares four unsigned files byte for byte with a fresh build. Tests use temporary keys. Neither step authenticates the publisher.
예행연습은 서명 전 파일 네 개를 재빌드 결과와 바이트 단위로 비교합니다. 테스트용 임시 키는 공식 배포자를 증명하지 않습니다.

## Before tagging · 태그 생성 전

1. Disclose that independent review is incomplete. Record risks and fixes. Obtain approval on the exact release commit. / 외부 독립 검토 미완료 사실과 미해결 위험, 조치 내역을 기록하고 최종 커밋을 승인받습니다.
2. Confirm that the Skill, CLI, guides and samples all use 1.0.0. Keep historical RC links. Repeat checks and compare manifest hashes across Windows, Linux and macOS. / 별도 버전 변경 후 세 운영체제에서 명세 해시가 같은지 확인합니다.
3. Follow the [publisher procedure](skills/shield-safe/references/release.md) with the new version and an independently verified fingerprint. Sign offline. Run the following from the approved v1.0.0 source. RC builds and unsigned builds must fail. / [배포자 절차](PUBLISH.ko.md)에 따라 오프라인으로 서명하고 아래 명령을 실행합니다. RC와 미서명 빌드에서는 실패해야 합니다.

```sh
python -I -B tools/preflight.py stable dist/v1.0.0 --public-key trusted/publisher.pub --trust trusted/trust.json
```

This local check requires exactly two ZIPs, the SBOM, the manifest and its signature. Check approvals, key ownership and the Git commit separately. Verify all five assets again after downloading them.
ZIP 두 개, SBOM, 명세, 서명 파일만 허용합니다. 검토 승인, 키 소유자와 커밋은 별도로 확인하세요. 게시 후 다섯 파일을 다시 내려받아 검증하세요.

---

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
