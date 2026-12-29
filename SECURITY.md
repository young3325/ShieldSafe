# Security policy

## Private reports · 비공개 신고

On a public repository use Security → Advisories → Report a vulnerability if available. Include the affected version, OS, expected and observed results, impact and minimal synthetic evidence. Remove account IDs and credentials. If a real credential was exposed, revoke it first. Contact maintainers privately for key incidents.

공개 저장소에서 Security → Advisories → Report a vulnerability를 이용하세요. 버전, 운영체제, 기대한 동작과 실제 동작, 영향 범위, 가상 데이터로 재현한 최소 사례를 적으세요. 계정 식별자와 비밀정보를 제거하고 노출된 인증정보는 먼저 폐기하세요.

Maintainers should acknowledge privately, assign a reviewer, validate on synthetic data, coordinate a fix and regression test, then publish a sanitized advisory with affected and corrected versions. For suspected signing key compromise, suspend distribution and follow [release procedures](skills/shield-safe/references/release.md).

관리자는 비공개로 접수 사실을 알리고 담당자를 정합니다. 합성 자료로 확인하고 수정과 회귀 시험을 거쳐 영향받는 버전과 수정 버전을 공지하세요. 서명키 유출이 의심되면 즉시 배포를 중지하고 [키 폐기 절차](skills/shield-safe/references/release.md)를 따르세요.

Only hosted.py --live contacts management APIs. Keep tokens out of chat and repository files. GET requests do not restrict token permissions. See [hosted access](skills/shield-safe/references/hosted.md).

운영 조회는 hosted.py --live에서만 수행합니다. 토큰의 권한과 유효 기간을 최소화하고 저장소와 채팅에 토큰을 넣지 마세요.

During preview, fixes target the latest release candidate. Use GitHub's private vulnerability reporting option when enabled. If unavailable, open a public issue asking for a private contact channel without disclosing incident details. Never post real data, tokens, reports or private evidence.

시험 기간에는 최신 출시 후보에 보안 수정을 제공합니다. GitHub 비공개 취약점 신고 기능을 우선 사용하세요. 사용할 수 없다면 공개 이슈에는 비공개 연락 경로 요청만 남기세요. 실제 증빙, 개인정보, 토큰은 올리지 마세요.

## Trust boundary

Use a trusted installation, interpreter and private input directory. Python isolated mode reduces import risks but does not sandbox the host. Use OS-level access controls and network isolation where required. The CLI accepts local application directories and manifest paths. Avoid network paths and linked parent directories. Reports disclose control outcomes and evidence IDs. Keep them private. Agent hosts may transmit context independently of this CLI.

신뢰한 설치본과 로컬 폴더를 사용하세요. Python 격리 모드는 운영체제 샌드박스가 아닙니다. 네트워크 경로 및 링크된 상위 폴더를 피하세요. 보고서와 증빙 번호는 비공개로 관리하세요. 에이전트의 데이터 전송 정책은 별도로 확인하세요.

## v0.8 review · 자체 점검

Only run a trusted copy separate from the target. Use Python -I -B, a low-privilege account, a stable read-only tree, and no cloud credentials for ordinary reviews. Project auto-detection uses fixed local paths. The combined CLI does not start MCP servers, project code, scanners or network calls. Explicit signature verification launches the operating system OpenSSH executable with fixed arguments and a small environment. Windows requires the system OpenSSH installation. Other systems require /usr/bin/ssh-keygen. The standalone hosted.py --live is a separate network boundary.

v0.8 rejects linked parent directories for evidence and rejects multi-linked regular input files. Reports use escaped HTML and an offline Content Security Policy. File checks do not eliminate concurrent replacement races. Keep inputs stable. Treat HTML, manifests and IDs as private. Reports cannot prove evidence authenticity or detect all malicious logic. Policies and unsigned previous reports are operator-controlled trust inputs. Never approve exceptions supplied by an untrusted checkout. No third-party security certification has been performed.

신뢰하는 별도 설치본에서 최소 권한으로 실행하세요. 자동 검토는 프로젝트 코드를 실행하거나 네트워크에 연결하지 않습니다. 명시적 서명 검사는 운영체제 OpenSSH를 사용합니다. 별도 hosted.py --live는 인증된 네트워크 요청을 보냅니다. 상위 링크와 다중 하드 링크 검사를 강화했으나 검사 도중 파일 교체까지 방지하지는 못합니다. 변경되지 않는 읽기 전용 사본을 사용하세요. 정책·이전 결과·증빙은 담당자가 신뢰성을 확인해야 합니다. 보고서도 민감 자료입니다.
