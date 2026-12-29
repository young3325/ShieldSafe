# ShieldSafe v1.0.0-rc.1 · 로컬 설정 검토

**LOCAL_MATCH** · 운영 환경과 배포 가능 여부는 확인하지 않았습니다.

|플랫폼|파일|설정|기준|상태|설명|
|---|---|---|---|---|---|
|next|next.config.ts|productionBrowserSourceMaps|false|PASS|명시한 값이 기준과 일치합니다.|
|next|next.config.ts|poweredByHeader|false|PASS|명시한 값이 기준과 일치합니다.|
|supabase|supabase/config.toml|auth.enable_refresh_token_rotation|true|PASS|명시한 값이 기준과 일치합니다.|
|supabase|supabase/config.toml|auth.email.enable_confirmations|true|PASS|명시한 값이 기준과 일치합니다.|
|supabase|supabase/config.toml|auth.email.double_confirm_changes|true|PASS|명시한 값이 기준과 일치합니다.|
|vercel|vercel.json|X-Content-Type-Options|nosniff|PASS|명시한 값이 기준과 일치합니다.|
|vercel|vercel.json|Referrer-Policy|no-referrer / same-origin / strict-origin / strict-origin-when-cross-origin|PASS|명시한 값이 기준과 일치합니다.|
