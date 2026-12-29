# Hosted checks · 운영 설정 검증

Choose a project you administer. Verify that the selected ref or ID actually serves production. A project can include multiple environments. Run from the trusted distribution, never from a third-party checkout with credentials. Network access requires the dedicated hosted.py command and --live. No real credentials are needed to run the tests.

관리 권한이 있는 프로젝트의 운영 식별자를 확인하세요. 한 프로젝트에 여러 배포 환경이 있을 수 있습니다. 토큰이 있는 상태에서는 신뢰하는 배포본에서만 실행하세요. hosted.py에 --live를 지정해야 요청합니다. 자동화 테스트에는 실제 토큰이 필요 없습니다.

## Access · 접근 권한

- Supabase Management API — project ref, 20 lowercase alphanumeric characters. Use a project-scoped fine-grained token with auth_config_read and database_ssl_config_read or appropriate OAuth read scopes. Publishable, anon and service_role keys are not Management API credentials. SSL enforcement is an experimental endpoint.
- Vercel — project ID beginning prj_ and optional team_ ID. Use a short-lived access token restricted to the intended account/team with the narrowest available project read access. The client only sends GET. It cannot guarantee that the token lacks write rights. Confirm the returned project and team match.
- Use --prompt locally for hidden input. For a controlled automation job provision SHIELDSAFE_SUPABASE_TOKEN and/or SHIELDSAFE_VERCEL_TOKEN via a secret manager. Never paste tokens into chat, arguments, tracked files, build logs or untrusted pull request jobs. Never use an agent to type the token. Existing workflows do not access either variable.

Supabase는 프로젝트에 한정한 관리 API 토큰과 auth_config_read 및 database_ssl_config_read 읽기 권한을 권장합니다. OAuth 범위는 auth:read와 database:read입니다. 앱 키로 대체할 수 없습니다. SSL API는 실험 단계입니다. Vercel은 대상 팀과 프로젝트 접근 범위 및 유효 기간을 가능한 한 줄이세요. 클라이언트는 GET만 사용하고 토큰 자체의 쓰기 권한은 검증하지 않습니다. Vercel 응답에서 프로젝트 ID와 지정된 팀 ID를 대조합니다.

직접 실행할 때 --prompt로 숨김 입력하세요. 자동화는 비밀 관리 도구에서 위 환경변수를 주입합니다. 대화창, 명령행 인수, 저장소, 로그, 외부 PR 작업에는 토큰을 넣지 마세요. 기본 워크플로는 운영 토큰을 읽지 않습니다.

## Policy · 기준

|GET|Field|Interpretation / 판정|
|---|---|---|
|[Supabase Auth](https://supabase.com/docs/reference/api/v1-get-auth-service-config)|refresh_token_rotation_enabled|true expected, false FAIL / 갱신 토큰 교체|
|Auth|mailer_autoconfirm|false expected, true REVIEW_REQUIRED / 이메일 자동 승인 검토|
|Auth|mailer_secure_email_change_enabled|true expected, false FAIL / 이메일 양쪽 확인|
|[Database SSL](https://supabase.com/docs/reference/api/v1-get-ssl-enforcement-config)|currentConfig.database|true expected, false FAIL only when appliedSuccessfully is true / 적용 성공 확인 후 SSL 강제 판정|
|[Vercel project](https://vercel.com/docs/rest-api/projects/find-a-project-by-id-or-name)|gitForkProtection|true expected, false REVIEW_REQUIRED / 포크 배포 승인|
|Project|ssoProtection or passwordProtection|Known deploymentType confirms a configured method only / 알려진 적용 유형을 표시하며 모든 URL 보호를 보증하지 않음|
|Project|protectionBypass|Empty object passes, entries require review / 예외가 있으면 직접 검토|

Disabled email auth requires manual review. A configured Vercel method can apply only to previews. Confirm domains, other protection methods and exceptions separately. There is no RLS, live traffic, database row, customer record or deployment access test.

이메일 인증이 비활성화된 경우 관련 항목은 검토 대상으로 둡니다. Vercel 보호 범위가 미리보기에 한정될 수 있습니다. 도메인과 실제 적용 범위를 별도 검토하세요. RLS·실제 사용자 접근·DB 행·배포 URL은 검사하지 않습니다.

## Result · 결과

- 0 SETTINGS_MATCH — selected settings match only / 선택 항목 일치
- 1 HOLD — explicit policy failure / 명시적 기준 위반
- 2 — request, invalid input, target mismatch or format error, takes precedence / 요청·입력·대상·형식 오류 우선
- 3 INCOMPLETE — review or missing evidence / 직접 검토 또는 확인 불가

NO_TOKEN = 토큰 없음, AUTH_DENIED = 인증 또는 권한 거부, RATE_LIMIT = 호출 제한, MISSING_OR_UNKNOWN = 필드 누락·알 수 없는 값. Denied and unavailable checks never pass. Reports expose a short, linkable project hash, policy statuses and UTC time. Keep them private. Some management responses can include unrelated sensitive settings. The CLI processes these in memory, never prints payloads and does not follow redirects. Each response is limited to 2 MiB with a 12-second socket timeout. No raw data is saved automatically.

관리 API는 요청하지 않은 민감한 필드도 반환할 수 있습니다. CLI는 메모리에서 처리하고 응답 본문을 출력하거나 자동 저장하지 않습니다. 리디렉션을 따르지 않으며 응답당 2 MiB, 소켓 타임아웃 12초를 적용합니다. 짧은 프로젝트 해시는 다른 보고서와 연관할 수 있으므로 비공개로 보관하세요. 이 보고서에는 이력 전자서명이 적용되지 않습니다.
