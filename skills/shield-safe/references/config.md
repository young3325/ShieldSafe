# Local policy · 로컬 설정 기준

These are ShieldSafe preferences for explicit declarations. FAIL means an explicit conflict with the local policy. REVIEW_REQUIRED includes intentional tradeoffs. Missing values are NOT_VERIFIED even when a framework has a documented default. ERROR means the input could not be evaluated reliably.

ShieldSafe의 명시적 설정 기준입니다. FAIL은 로컬 기준과 명시한 값이 충돌하는 경우입니다. 의도적인 선택일 수 있으면 REVIEW_REQUIRED로 표시합니다. 기본값이 있는 경우에도 선언 누락은 NOT_VERIFIED, 입력 오류는 ERROR로 표시합니다.

|Setting / 설정|Expected / 기준|If different / 불일치|Why / 이유|
|---|---|---|---|
|productionBrowserSourceMaps|false|REVIEW_REQUIRED|Review source distribution / 소스맵 공개 의도 확인|
|poweredByHeader|false|REVIEW_REQUIRED|Reduce framework disclosure / 프레임워크 정보 최소화|
|auth.enable_refresh_token_rotation|true|FAIL|Rotate refresh tokens / 갱신 토큰 교체|
|auth.email.enable_confirmations|true|REVIEW_REQUIRED|Review email ownership checks / 이메일 소유 확인 정책 검토|
|auth.email.double_confirm_changes|true|FAIL|Confirm email change at both addresses / 변경 전후 주소에서 이메일 변경 확인|
|X-Content-Type-Options|nosniff|FAIL|Limit MIME sniffing / 콘텐츠 유형 추측 제한|
|Referrer-Policy|no-referrer, same-origin, strict-origin, strict-origin-when-cross-origin|REVIEW_REQUIRED|Limit referrer disclosure / 참조 URL 전달 범위 제한|

## Scope · 적용 범위

- Next.js — next.config.js, .mjs, .ts, .mts. Simple object literals exported directly or via a single const. Supports a type-only NextConfig import and optional annotation. No plugins, functions, spreads, expressions or full syntax validation. Unsupported constructs require review.
- Supabase — supabase/config.toml or supabase/config.jsonc. Local Auth declarations only. Disabled Auth requires manual review. Hosted Auth, grants, RLS and actual user permissions require separate evidence.
- Vercel — vercel.json headers using one unconditional source `/(.*)` per header. Scoped, conditional and duplicate declarations require review. vercel.ts requires manual review. Hosting protections, dashboard overrides and final HTTP responses remain unverified.

Next.js는 단순 객체 내보내기만 해석하며 전체 문법 검사와 동적 코드 실행을 하지 않습니다. Supabase는 로컬 인증 설정만 확인하므로 실제 호스팅 설정과 RLS는 별도 검증해야 합니다. Vercel은 헤더별로 조건 없는 전역 규칙 `/(.*)` 하나만 판정합니다. 조건부·중복 선언, vercel.ts는 직접 검토하세요. 배포 보호와 실제 응답은 별도 확인이 필요합니다.

Use a stable local snapshot in a trusted directory. Limit 256 KiB per UTF-8 file. Linked paths, ambiguous files and parent traversal are unsupported. Only fixed file names are read. No raw values are printed. This parser does not enforce an OS sandbox or prevent concurrent file replacement.

신뢰하는 로컬 폴더의 변경되지 않는 복사본을 사용하세요. 파일당 UTF-8 256 KiB 제한입니다. 링크 경로, 복수 설정 파일, 상위 경로 이동은 지원하지 않습니다. 지정된 파일명만 읽고 원본 값을 출력하지 않습니다. 운영체제 격리나 실행 중 파일 교체 방지는 제공하지 않습니다.

[Next.js source maps](https://nextjs.org/docs/app/api-reference/config/next-config-js/productionBrowserSourceMaps) · [Powered by](https://nextjs.org/docs/app/api-reference/config/next-config-js/poweredByHeader) · [Supabase config](https://supabase.com/docs/guides/local-development/cli/config) · [Vercel headers](https://vercel.com/docs/project-configuration/vercel-json#headers)
