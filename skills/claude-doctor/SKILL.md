---
name: claude-doctor
description: Use when checking the Claude egress IP and browser environment on a personal computer, including IP reputation, residential/datacenter and native/broadcast attributes, DNS leakage, WebRTC UDP, timezone, browser fingerprints, local exit history and security indicators. Also use for Claude client installation, network and authentication troubleshooting. 触发词：Claude 出口 IP、IP 纯净度、住宅 IP、原生 IP、DNS 泄露、WebRTC、浏览器指纹、Claude 连不上。
---

# Claude Doctor

Diagnose the local computer's network and browser environment for Claude. For a reported client error, distinguish local installation, network, authentication and service faults before changing configuration.

## Commands

| Invocation | Behavior |
| --- | --- |
| `claude-doctor` or `claude-doctor check` | Default. Run read-only diagnostics and report findings. |
| `claude-doctor check claude` | Run the [local Claude egress and browser environment check](references/claude.md) on the affected computer and present its standalone HTML report. |
| `claude-doctor repair` | Repair confirmed issues from the latest check, within the user's approved scope. |

Interpret natural-language requests the same way. A generic request to fix Claude starts with `check`; an explicit `repair` without a current diagnostic report starts with `check` too. Never transition automatically from check to repair.

In `check`, do not write configuration, install/update software, restart applications or services, clear caches, sign out, or change DNS, proxy or credentials. Reference documents describe possible remedies, not permission to apply them.

After every check, follow [the guided next-step workflow](references/follow-up.md) in the conversation, not just the report. If a local fault has a verified cause and a concrete repair plan, offer one-click repair and apply only the approved changes. If only review prompts or incomplete evidence exist, offer read-only review instead. Never modify settings merely to raise a score or reduce apparent account risk.

## Check workflow

For `check claude`, follow [the local environment workflow and report format](references/claude.md). Run an isolated headless browser on the affected computer; never open, attach to, or read the user's browser profile or UI for this check. Use the workflow below for general troubleshooting.

1. **Identify the failing surface.** Determine OS, shell, Claude web/Desktop/Code/API, client version, exact redacted error, when it started and whether other clients work. Detect the environment using local tools; ask only for missing facts. If the agent runs remotely, collect results from the affected computer rather than diagnosing its own host.
   If no symptom is specified, start with [network diagnosis](references/network.md): public network information (with consent), DNS, address-family observations, HTTPS and proxy configuration. Then check official service status and installed client/configuration presence. Client diagnostics are supplementary. Mark unavailable or inapplicable checks SKIP; do not require an error before starting.
2. **Check service and eligibility.** Check [official service status](https://status.claude.com/) and [supported countries/regions](https://www.anthropic.com/supported-countries). An outage, unsupported location or account restriction is not a local DNS fault.
3. **Collect evidence.** Follow the relevant branches below. Run read-only probes yourself where available, record the failing layer, and distinguish observations from hypotheses. Never print credentials, cookies, authorization headers, complete settings or environment dumps.
4. **Report findings.** Use the sectioned [health report format](references/report.md), with a status overview, diagnostic panels and prioritized recommendations tied to individual check IDs. For actionable failures, propose a scoped repair plan and wait for confirmation as described above. For an outage or account restriction, report the official next step rather than proposing unrelated local changes.

## Repair workflow

1. Verify that the approved findings still apply. If the check is stale or missing, repeat relevant read-only probes; obtain confirmation for any new repair scope.
   Treat replies such as `一键排查` or `一键复核` as requests for read-only diagnosis; `一键修复` after a concrete plan is approval for that plan only. If no plan exists yet, diagnose first and present it. Do not ask for repeat approval of the same approved scope.
2. **Repair one cause at a time.** Prefer application-local changes over system-wide ones. Back up affected settings, preserve unrelated settings and apply only approved changes using supported configuration and official installation instructions.
3. **Verify.** Repeat the failed probe and the original operation in the affected client. If login requires user interaction or a test would consume paid API usage, let the user perform or authorize it. Roll back ineffective changes; do not claim a repair based only on a successful DNS lookup.

## Branch selection

| Symptom | Read / action |
| --- | --- |
| DNS failure, timeout, TLS, proxy, intermittent connectivity | [Network diagnosis](references/network.md) |
| CLI missing, install/update, Desktop startup, settings conflicts | [Client and authentication](references/client.md) |
| Login, OAuth, 401, 403, 429, 5xx | [Client and authentication](references/client.md) |
| Browser only | Check browser extensions, site-specific settings, system clock and official login flow; compare with a clean browser profile without deleting the existing one. |

Use third-party diagnostics only with the user's consent. Public IP information describes the observed network path; neither IP attributes nor third-party reputation establish Anthropic account status. For access restrictions, use official eligibility, verification and support channels; do not alter identity signals or bypass access controls. Keep TLS certificate validation enabled.

## Result

For `check claude`, present a link or inline preview of the generated [HTML environment report](references/claude.md). For general checks and corresponding post-repair reports, follow [the general health report](references/report.md). Include observed evidence and reasons for unavailable checks. In repair mode, compare before/after evidence and report verification and rollback status.

Do not require the user to run commands the agent can safely execute on the affected host.
