# Guided next steps

After presenting the report link, explain the most important finding in one sentence and actively offer the appropriate next step in the user's language. Do not merely leave a link or command. Use the host's interactive choice tool when available, otherwise ask for a short reply. The user does not need to type a shell command.

| Evidence | Recommended choice | What the agent does |
| --- | --- | --- |
| Confirmed, locally repairable cause with a concrete plan | 一键修复（推荐） / 查看方案 / 暂不处理 | Apply only the plan approved by the user; back up and verify. |
| Failed connection, startup or request; cause not established | 一键排查（推荐） / 查看处理说明 / 暂不处理 | Run relevant read-only checks, distinguish service/account errors from local faults, then offer repair only if justified. |
| Environmental review prompts or incomplete observations | 一键复核（推荐） / 查看详细说明 / 暂不处理 | Explain or verify the existing evidence without changing settings. |
| Official incident, eligibility or account restriction | 查看官方处理途径 / 暂不处理 | Explain official status, verification or support options; no local repair to circumvent restrictions. |
| No actionable findings and no unresolved checks | None | State that no repair is indicated and stop. |

For `check claude`, the generated report's next-step classification is a starting point, not a verified root cause. `diagnose` means an observed failure; `review` means an observation or gap in evidence; `none` means no follow-up indicated by the sampled checks. The agent must also consider the user's reported symptom, official status, and any other verified findings. For example, a reachable local gateway does not prove the service works, and a failed model request alone does not establish why it failed.

## One-click repair interaction

1. Reuse the latest report. If the cause is not established, perform the necessary read-only local diagnosis after the user selects follow-up. Do not offer an executable repair solely because an environmental score is low. Do not change IP, identity, fingerprints, time zone, DNS or routing to avoid provider restrictions or improve apparent account risk.
2. Once a supported local repair is justified, present a short plan: observed error, verified cause, exact settings/files or service affected, intended change, interruption/impact, backup and rollback, and retest. For example, a verified invalid user-owned JSON settings file may be repaired by correcting its syntax while preserving unrelated values. Offer `一键修复（推荐）`, `查看方案`, and `暂不处理`.
3. After explicit approval of that plan, carry out authorized changes, repeat the affected probe and verify the original operation. No extra confirmation for each already approved step. If a new cause or change falls outside the approved plan, obtain approval for that scope. Do not reuse a previous paid test authorization for a new model request unless it covered the retest.
4. Present before/after evidence, whether the issue is resolved, backup/rollback status, and any remaining manual action. If the repair is ineffective, restore the changed settings when appropriate. A higher environmental score is not a repair success criterion.

`一键排查` and `一键复核` authorize only read-only follow-up, not writes. `一键修复` authorizes a previously presented concrete plan, not an unspecified optimization. `暂不处理` leaves the machine unchanged. A standalone HTML report is an informational snapshot: its instructions lead back to the agent conversation, and it cannot modify the system itself.
