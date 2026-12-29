<h1 align="center"><img src="assets/header.svg" width="100%" alt="ShieldSafe"></h1>

<p align="center"><strong>Minimum security checks before you ship an AI-built app</strong></p>
<p align="center"><b>English</b> · <a href="README.ko.md">한국어</a> · <a href="https://github.com/young3325/ShieldSafe/releases/tag/v1.0.0-rc.1">v1.0.0-rc.1</a> · <a href="GUIDE.md">User guide</a> · <a href="VALIDATION.md">Validation</a> · <a href="https://github.com/young3325/ShieldSafe/issues/1">Feedback</a></p>

ShieldSafe reads local settings and scan reports to show **what to fix and what still needs evidence**. The baseline runs offline with Python 3.11+ and its standard library.

## Start here

**Already installed the Skill?** Ask your agent in a trusted workspace.

> Use ShieldSafe to check my app at /path/to/my-app offline. Show what blocks release, what to fix first and what you could not verify. Leave my files unchanged.

**Prefer the terminal?** Open a reviewed checkout containing `check.py` with Python 3.11+. Run this to try the sample.

```sh
python -I -B check.py
```

Expect `INCOMPLETE` (exit 3) with 7 checks passed and 3 missing inputs. Add the path to your app for a real offline check.

```sh
python -I -B check.py "/home/me/my-app"
```

Keep ShieldSafe outside your app. No API keys needed. The older RC.1 ZIP lacks this shortcut. Use its [original command](#quick-start).

## Preparing v1.0.0

**The published download remains an unsigned v1.0.0-rc.1 preview.** The one-line installer follows repository updates. Use the [RC files](https://github.com/young3325/ShieldSafe/releases/tag/v1.0.0-rc.1) for a fixed preview. Checksums alone cannot identify the publisher.

- **Try it offline.** Run the [sample](#quick-start) without credentials. Missing reports stay unverified. The baseline does not monitor live attacks.
- **Review the build.** [Rebuild both archives](RELEASE.md) and compare [validation results](VALIDATION.md). Independent review and official signing are pending.
- **Share feedback.** [Tell us](https://github.com/young3325/ShieldSafe/issues/1) your OS, Python version, expected and actual results using a fictional app. [Report sensitive issues privately](SECURITY.md).

## Install the Agent Skill

Run this in a **trusted tools workspace** outside the app you will inspect. Installation needs Git, Node.js 22.20+ with npm/npx and internet access. Python 3.11+ runs the checks.

```sh
npx skills add young3325/ShieldSafe
```

1. Check the source and the skill name `shield-safe`. Choose **Project** for this workspace, keep **Universal** and select **Claude Code** if needed.
2. Choose **Copy to all agents** for the tested Windows setup. Review the destinations and confirm. Decline the optional `find-skills` offer.
3. Open a fresh session in the tools workspace. In Gemini CLI, run `gemini skills list` from that directory. Project skills can be hidden in untrusted folders. Keep unfamiliar projects untrusted.

| Client | Project file with Copy | Check discovery |
|---|---|---|
| Codex | `.agents/skills/shield-safe/SKILL.md` | Look for `$shield-safe` in the skill picker |
| Claude Code | `.claude/skills/shield-safe/SKILL.md` | Look for `/shield-safe` |
| Gemini CLI | `.agents/skills/shield-safe/SKILL.md` | Look for `shield-safe [Enabled]` |

Try asking “Use ShieldSafe with --baseline on /absolute/path/to/my-app. Keep it offline and list missing evidence.” The Skill install excludes the sample project. For the example below, use the source ZIP.

<details>
<summary>Install for all three clients without prompts · security notes</summary>

Use only in a clean, reviewed project. This skips confirmations and may replace a same-name skill. Shared agent folders can expose skills to other compatible clients.

```sh
npx --yes skills@1.13.0 add young3325/ShieldSafe --skill shield-safe --agent codex claude-code gemini-cli --copy --yes
```

The short command runs the third-party [Skills CLI](https://github.com/vercel-labs/skills) and fetches the current repository. The longer command pins the installer only. Check the recorded source and commit in `skills-lock.json` before use. The installer can send telemetry and security audit requests. Installed skills run with the host's permissions. Review the code before granting access. For a fixed preview use the RC.1 ZIP below.

Windows discovery tested with Codex CLI 0.180.0-alpha.5.1, Claude Code 2.1.358 and Gemini CLI 0.74.1. The installed Python runner was tested separately. Model responses were not evaluated.

</details>

| Choose a starting point | Download | First step |
|---|---|---|
| Try the sample in a terminal | [Source ZIP](https://github.com/young3325/ShieldSafe/releases/download/v1.0.0-rc.1/ShieldSafe-v1.0.0-rc.1-source.zip) | Extract and follow [Quick start](#quick-start) |
| Codex · Claude Code · Gemini CLI | [Skill ZIP](https://github.com/young3325/ShieldSafe/releases/download/v1.0.0-rc.1/ShieldSafe-v1.0.0-rc.1-skill.zip) | Follow the [agent setup guide](GUIDE.md#install-across-agents) |

> [!IMPORTANT]
> **Unsigned release candidate.** Review the code and try the sample app first. No API keys or production data are required.

## Quick start

Extract the source ZIP and run this command from the directory containing the README with Python 3.11 or later.

```sh
python -I -B skills/shield-safe/scripts/audit.py examples/app --baseline --lang en
```

> **Sample result · `INCOMPLETE`**  
> 🟢 **7 passed**　Local settings match the checks.  
> 🟡 **3 unverified**　Production evidence and the Gitleaks and OSV-Scanner reports are missing.

Exit code `3` is expected for the sample. See [Before you ship](#before-you-ship) for the missing inputs.

Replace `examples/app` with the absolute path to your app. Keep ShieldSafe outside the project you inspect.

```sh
python -I -B skills/shield-safe/scripts/audit.py "/home/me/my-app" --baseline --lang en
```

<details>
<summary>Use Codex, Claude Code or Gemini CLI</summary>

Follow the [installation guide](GUIDE.md#install-across-agents) to install a reviewed copy of the shield-safe folder. In a fresh session, try this request.

> Use ShieldSafe with --baseline on this project. Separate release blockers, priority fixes and missing evidence. Keep the review offline and leave my files unchanged.

Check the host's data sharing settings. Keep raw reports and private keys out of chat.

</details>

## Read the result

| Report | Next step |
|---|---|
| `HOLD` · 1 | Pause release, fix high-priority failures and rerun. |
| `INCOMPLETE` · 3 | Supply missing evidence and review unresolved items. |
| `ACCEPTED_RISK` · 4 | Check the owner and expiry of each accepted risk. |
| `REVIEW_COMPLETE` · 0 | Selected checks are complete. A human decides whether to ship. |
| Input or processing error · 2 | Correct the paths or data format and retry. |

## Before you ship

| Question | What ShieldSafe reviews |
|---|---|
| Did a secret enter the codebase? | A supplied [Gitleaks report](GUIDE.md#gitleaks-and-osv-scanner-reports). |
| Did a scanner flag vulnerable dependencies? | A separately generated OSV-Scanner report. |
| Are application settings appropriate? | Supported declarations in detected Next.js, Supabase and Vercel configs. |
| Did you test sign-in and data boundaries? | [Production evidence](GUIDE.md#release-evidence-example). Record actual tests that users cannot access one another's data. |
| Do AI tools have excessive access? | Declared permissions in supported local agent and MCP configurations. |

`--baseline` never installs or launches scanners. Put `gitleaks.json`, `osv.json` and `evidence.json` in a private directory. Supply it with `--inputs` and pass the matching numeric `--project` ID. [Inputs and policies](skills/shield-safe/references/audit.md)

## More tools

- [Docker and cloud](GUIDE.md#docker-and-cloud-storage-review) · Container privileges and storage snapshots
- [Hosted checks](GUIDE.md#read-only-hosted-project-checks) · Explicitly requested Supabase and Vercel management API reads
- [GitHub Actions](GUIDE.md#github-actions-and-signed-history) · Automated tests and recurrence tracking
- [Release verification](skills/shield-safe/references/release.md) · Signatures and SBOM

## How did your first run go?

Which setup did you use, and where did you get stuck? [Leave a public comment](https://github.com/young3325/ShieldSafe/issues/1) · [Report a vulnerability privately](https://github.com/young3325/ShieldSafe/security/advisories/new)

Keep logs, screenshots and tokens out of public comments.

---

[Release notes](RELEASE.md) · [Contributing](CONTRIBUTING.md) · [Apache-2.0](LICENSE)
