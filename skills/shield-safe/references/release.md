# Release trust · 배포 검증

The initial local 1.0.0-rc.1 build is unsigned. Missing signatures must fail. Read this guide from trusted source. The distribution never installs or chooses a trusted publisher. Users control the policy.
초기 로컬 빌드는 미서명 상태입니다. 서명이 없으면 실패해야 합니다. 신뢰하는 경로로 확보한 검증 프로그램과 사용자가 관리하는 정책을 사용하세요.

## Verify · 사용자 검증

1. Obtain the expected version, publisher public key and SHA-256 fingerprint independently. Check the current revocation notice through a previously trusted channel. Do not use a key or trust file just because it came with the release.
2. Store the public key as publisher.pub in a protected local directory. Inspect it with `ssh-keygen -lf publisher.pub -E sha256`. Compare the entire SHA256: value. Create a UTF-8 trust.json there with the structure below. Replace the placeholder and retain previously revoked fingerprints.
3. Place both ZIPs, ShieldSafe-v1.0.0-rc.1.cdx.json, ShieldSafe-v1.0.0-rc.1.json and ShieldSafe-v1.0.0-rc.1.json.sig in a stable private folder. Run the trusted v1 verifier before extracting anything.

독립적으로 확인한 버전과 공개키 지문, 최신 폐기 공지를 준비하세요. 공개키는 보호된 폴더에 보관하고 지문 전체를 대조합니다. 아래 예시의 active를 실제 지문으로 바꾸고 revoked에는 과거 폐기 지문을 유지합니다. 두 ZIP, SBOM, 명세와 서명 파일을 한 곳에 두고 압축 해제 전에 검증하세요.

```json
{"version":"1.0.0-rc.1","active":"SHA256:REPLACE_WITH_VERIFIED_FINGERPRINT","revoked":[]}
```

```sh
python -I -B skills/shield-safe/scripts/release.py verify dist/v1.0.0-rc.1 --public-key trusted/publisher.pub --trust trusted/trust.json
```

Exit 0 verifies the signature, version, exact archive and SBOM hashes and sizes against your local policy. The manifest uses schema shieldsafe-release-2. Unrelated files are ignored. Stop on any error. This offline check cannot detect a stale policy, guarantee key ownership or prove software safety. Only use the verified files.
종료 코드 0은 로컬 정책과 서명, 버전, ZIP 두 개와 SBOM의 크기·해시 일치를 뜻합니다. 오류가 발생하면 설치하지 마세요. 이외의 파일은 검사하지 않습니다. 오프라인 검증만으로 정책의 최신성, 키 소유자 또는 코드 안전성을 보장할 수 없습니다.

## Publisher · 배포자

Build once using `python -I -B tools/build.py dist/v1.0.0-rc.1` from trusted source. Independently reproduce the build before signing. Keep the encrypted Ed25519 private key offline, outside repositories and agents. Only the designated publisher should run the following command manually. Recheck with the command above. Publish exactly the five files together. Never distribute trust.json as automatic authority.
신뢰하는 소스로 빌드를 재현하고 검토한 담당자만 아래 명령을 실행하세요. 비밀키는 저장소와 에이전트에서 분리하세요. 서명 후 재검증하고 파일 다섯 개만 함께 게시하세요.

```sh
ssh-keygen -Y sign -f /secure/publisher -n shieldsafe-release-v1 dist/v1.0.0-rc.1/ShieldSafe-v1.0.0-rc.1.json
```

## Rotation and compromise · 교체와 폐기

For planned rotation, announce old and new fingerprints with effective dates via independent channels in advance. For compromise, stop distribution immediately, quarantine affected versions and publish a dated revocation through multiple verified channels. Do not rely on the compromised key. Add its fingerprint to revoked before trusting a new key. Rebuild from reviewed source with a new version and reverify. No automatic revocation feed is configured.
계획 교체 시 이전·새 지문과 적용일을 미리 공지하세요. 유출이 의심되면 배포 중단, 영향 버전 격리, 별도 경로로 폐기 시각과 지문 공지 순으로 대응합니다. 유출된 키에 의존하지 마세요. 사용자는 기존 지문을 revoked에 추가하고 새 지문을 확인해 active를 교체합니다. 새 버전으로 다시 빌드하고 검증하세요. 폐기 공지는 자동 반영되지 않습니다.

[OpenSSH](https://man.openbsd.org/ssh-keygen) · [CycloneDX](https://cyclonedx.org/docs/1.6/json/)
