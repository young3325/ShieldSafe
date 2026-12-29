# ShieldSafe v1.0.0-rc.1 · Local configuration review

**LOCAL_MATCH** · Production settings and release readiness remain unverified.

|Platform|File|Setting|Expected|Status|Details|
|---|---|---|---|---|---|
|next|next.config.ts|productionBrowserSourceMaps|false|PASS|Explicit declaration matches.|
|next|next.config.ts|poweredByHeader|false|PASS|Explicit declaration matches.|
|supabase|supabase/config.toml|auth.enable_refresh_token_rotation|true|PASS|Explicit declaration matches.|
|supabase|supabase/config.toml|auth.email.enable_confirmations|true|PASS|Explicit declaration matches.|
|supabase|supabase/config.toml|auth.email.double_confirm_changes|true|PASS|Explicit declaration matches.|
|vercel|vercel.json|X-Content-Type-Options|nosniff|PASS|Explicit declaration matches.|
|vercel|vercel.json|Referrer-Policy|no-referrer / same-origin / strict-origin / strict-origin-when-cross-origin|PASS|Explicit declaration matches.|
