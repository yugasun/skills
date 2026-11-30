# Health report format

Use this report contract for general `check` and the corresponding post-repair recheck. For `check claude`, use the dedicated [local environment report](claude.md). Render in the user's language as Markdown and keep sections in order.

## 1. Health overview

Start with `Claude Doctor — 健康检查报告`, local timestamp, affected OS and client scope, and the overall status. Show counts of PASS, FAIL, WARN and SKIP across individual checks (count each check ID once). Use the following rules:

| Status | Meaning |
| --- | --- |
| ✅ PASS | The specific probe met its success criterion. |
| ❌ FAIL | Observed evidence confirms a failure of the checked function. |
| ⚠️ WARN | An anomaly, incomplete evidence or external degradation warrants attention. |
| ⏭️ SKIP | Not tested or not applicable; always give the reason. |

Overall FAIL if any applicable check fails; otherwise WARN if any warning exists or an essential check was skipped; otherwise PASS. Do not calculate an IP trust score, probability of account restriction or numeric security rating. A passing unauthenticated HTTP probe does not establish functional access or account health.

## 2. Diagnostic panels

Use stable IDs in the first column, then 检查项 / 实测结果 / 状态. Include at least these panels and mark inapplicable checks SKIP.

| Panel | Checks to include |
| --- | --- |
| 公网网络信息 | E01 observed public IP family/address (masked); E02 provider/ASN and country if returned by the authorized source; E03 external network diagnostic availability. Include source, timestamp and tested client context. |
| 网络连接 | N01 web host HTTPS; N02 official API host HTTPS; N03 configured API endpoint if different; include HTTP status, DNS/TCP/TLS/total timings where measured, and the network context tested. |
| DNS 与地址族 | D01 OS resolver result; D02 configured resolver visibility; D03 A/AAAA or address-family connectivity where relevant. Distinguish resolver configuration from an observed DNS answer. |
| 代理与连接稳定性 | P01 system proxy state; P02 shell/application proxy setting presence; P03 intermittent failures or timing evidence if available. |
| 认证与配置 | A01 authentication mode/configuration presence; A02 actual authenticated operation if authorized; A03 endpoint/settings conflicts. Presence is not proof of validity. |
| 官方服务状态 | S01 current official overall status; S02 affected components; include fetch time and source. |
| 客户端与设备（辅助） | C01 OS and architecture; C02 Claude Code version and PATH; C03 Desktop version or platform availability; C04 relevant settings validity; C05 clock if relevant. |

Place the public network panel first. Follow [network.md](network.md) with consent and mark E01–E03 SKIP without it. Label the source and network context for every observation. Device fingerprints are outside the general check's scope.

For each FAIL/WARN, the row must identify an observed value or error, not merely a generic symptom. For SKIP, state the missing permission, tool, data or applicability. For PASS, state exactly what passed. Avoid raw logs, credentials and identifying network details.

## 3. 修复建议（按优先级）

Group related failing or warning checks by likely root cause. Give every FAIL/WARN a recommendation or an explicit reason why no local change is justified. Use this table:

| 优先级 | 关联检查 ID | 可能原因与依据 | 建议操作 | 预期结果 / 验证 | 是否需确认 |
| --- | --- | --- | --- | --- | --- |

Use P1 for a confirmed blocking fault, P2 for degradation and P3 for optional improvements. Label causes confirmed, likely or unknown; rank evidence ahead of speculation. For a proposed local modification, state the exact affected setting/file, intended change, likely impact and rollback method beneath the table if it does not fit. For an official service incident, recommend checking status and retesting after recovery, not changing local settings. For account restrictions, direct the user to official support/verification. For gaps in evidence, suggest the next diagnostic probe rather than a speculative fix.

Use the [guided next-step workflow](follow-up.md) after presenting this report. If there is no actionable local fault, do not request repair approval; offer read-only follow-up for unresolved checks. Otherwise list only actionable plan IDs and offer one-click repair of those changes. Check mode never applies them.

## 4. Repair verification (repair mode only)

Compare each approved change with its check-mode baseline. For every affected ID include before/after observations, change and rollback status, and whether the original operation works. Recompute the overview from the post-repair results; preserve SKIP for untested functionality. End with unresolved findings and whether anything needs user action.
