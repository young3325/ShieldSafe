# Agent permissions and Skill provenance · 권한과 출처

Use a separate, trusted installation of ShieldSafe. Never start a target Skill, MCP server or project script to verify it. Use an immutable local snapshot and restrict write access. These tools run offline. Do not share settings, private keys or raw inventory files with the model.

별도 신뢰 경로에서 받은 ShieldSafe로 검사하세요. 검사 대상 Skill이나 MCP 서버는 실행하지 않습니다. 수정이 일어나지 않는 로컬 복사본을 사용하세요. 설정 원본, 개인키, 파일 목록을 채팅에 올리지 마세요.

## Configuration · 설정

- [Codex](https://developers.openai.com/codex/mcp/) — config.toml. Selected sandbox, approval and workspace settings, shell_environment_policy.set, mcp_servers, enabled_tools and explicit tool approval overrides.
- [Claude Code](https://code.claude.com/docs/en/permissions) — run separately for settings.json and [project .mcp.json](https://code.claude.com/docs/en/mcp). Review defaultMode, permissions.allow, additional directories and the MCP transport. Tool scope cannot be inferred from .mcp.json alone.
- [Gemini CLI](https://geminicli.com/docs/tools/mcp-server/) — settings.json. Selected tools.allowed and mcpServers declarations including trust and includeTools.

Each run covers one UTF-8 file up to 1 MiB, 256 declared servers. MCP-1 is the first server in file order. No merging across layers, inherited permissions, disabled status, plug-ins or live discovery. A disabled declaration is still reviewed as stored. No server is started. JSON inputs must use strict JSON.

한 번에 UTF-8 파일 하나, 최대 1 MiB와 서버 256개를 처리합니다. MCP-1은 선언 순서상 첫 서버입니다. Claude Code 설정과 .mcp.json은 각각 검사하세요. 실제 활성 권한, 플러그인, 환경 상속, 비활성화 여부, 여러 설정 계층은 합산하지 않습니다. 비활성 선언도 저장 상태를 검토합니다. JSON 주석은 지원하지 않습니다.

### Policy · 정책

Pass --policy with a trusted JSON document containing agent and servers. Each server maps to a list of permitted tool names. Use exact names, no wildcards. A server missing from the policy or tools outside the allowed set trigger HOLD. Missing or empty tool declarations cannot establish effective denial. Policy limits only names. Use --baseline with a different, previously approved configuration in the same format to detect other changes, including endpoints, commands, arguments and unrelated settings. Any difference in parsed content triggers HOLD, even a deliberate restriction. Review and update the reference separately. Protect it as sensitive data.

--policy에는 에이전트 종류와 허용한 서버별 도구 이름을 정확히 지정하세요. 없는 서버 또는 허용 범위를 벗어난 도구는 HOLD입니다. 도구 선언이 없거나 빈 경우 실제 차단을 입증하지 못합니다. 서버 이름이 같아도 실행 명령이나 주소가 다를 수 있습니다. 별도로 승인한 같은 형식의 설정 파일을 --baseline으로 지정하면 해석된 전체 내용을 비교합니다. 권한 축소나 무관한 변경도 HOLD가 되므로 담당자가 변경을 검토하세요. 기준 파일도 민감하게 관리하세요.

```json
{"agent":"codex","servers":{"docs":["read_docs"]}}
```

Literal credentials are flagged heuristically in selected environment, header and credential fields. Simple dollar variable references are recognized. Suspicious command arguments and other literal environment values require review. No environment lookup or expansion. The tool cannot prove absence of secrets. It emits generic rule names and ordinal labels only. 0 means selected declarations match, 1 means a policy conflict, 2 invalid input and 3 incomplete review.

인증정보 검토는 일부 환경변수·헤더·인수와 필드명에 대한 규칙 기반 추정입니다. 단순 변수 참조를 구분하며 환경변수 값을 조회하지 않습니다. 임의의 문자열에 담긴 키나 인코딩한 값은 놓칠 수 있습니다. 서버 이름 대신 순번을 출력합니다. 종료 코드는 0 기준 일치, 1 충돌, 2 입력 오류, 3 미완료입니다.

## Signed inventory · 서명된 파일 목록

A trusted maintainer prepares the inventory from the exact reviewed release tree, including any packaged LICENSE. Use a full 40-character lowercase Git commit ID and the Skill path. Verify the commit separately. Sign the manifest outside the target tree with a dedicated Ed25519 key using OpenSSH. Keep the .sig beside the manifest. Use Bash or PowerShell 7.4+ for byte-preserving output. Replace all example values. No real publisher key is bundled.

신뢰하는 배포 담당자가 LICENSE까지 포함한 정확한 배포 폴더에서 기준 목록을 생성합니다. 원본 Git 커밋을 독립적으로 확인하고 소문자 40자리 해시와 Skill 경로를 사용하세요. 별도의 Ed25519 개인키로 대상 폴더 밖에서 서명합니다. .sig는 목록 파일 옆에 둡니다. 예시 값은 실제 값으로 바꾸세요. 배포자의 실제 서명키는 포함하지 않습니다.

```sh
python -I -B skills/shield-safe/scripts/provenance.py trusted-release --inventory --source owner/repo@0123456789abcdef0123456789abcdef01234567:skills/example > skill-manifest.json
ssh-keygen -Y sign -f "$HOME/shieldsafe_signer" -n shieldsafe-skill-v1 skill-manifest.json
```

The verifier obtains the expected source and trusted signer public key independently. Never generate the reference from the installation being checked. The CLI checks the signed source assertion and compares SHA-256 over every regular file. It does not fetch Git history, check signer identity beyond the supplied key, or attest safety. It ignores timestamps, executable permissions and empty directories. Changed line endings or generated caches cause drift. Reject links, hard links, reparse points and special files. Limits are 2,048 entries, 24 levels, 8 MiB per file and 32 MiB total.

검증자는 신뢰할 공개키와 예상 출처를 검사 대상과 별도로 확보합니다. 대상 자체로 기준 목록을 만들지 마세요. 서명된 출처 선언과 모든 일반 파일의 SHA-256을 비교합니다. 실제 원격 Git 이력이나 작성자 신원, 코드의 안전성은 보증하지 않습니다. 권한 비트·시각·빈 폴더는 비교하지 않으며 줄바꿈과 캐시 파일도 변경으로 처리합니다. 링크와 특수 파일은 거부합니다. 최대 2,048개 항목, 깊이 24단계, 파일당 8 MiB, 총 32 MiB입니다.

```sh
python -I -B skills/shield-safe/scripts/provenance.py installed-skill --manifest skill-manifest.json --public-key signer.pub --source owner/repo@0123456789abcdef0123456789abcdef01234567:skills/example
```

0 SIGNED_MATCH / 서명 및 파일 일치. 1 DRIFT / 파일 추가·삭제·변경. 2 UNVERIFIED / 신뢰 근거 부족, 잘못된 출처, 서명 또는 파일 오류. Inventory mode alone never verifies provenance.
