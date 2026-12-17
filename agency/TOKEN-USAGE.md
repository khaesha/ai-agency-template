# Token usage

Use the measurement end time in the token log time zone from [PROJECT.md](PROJECT.md). The default is `Asia/Jakarta` (WIB, UTC+07:00). If a report spans several days, record its time range under the end date. Use only verified per-day measurements in the daily summary and mark the summary partial if a multi-day total cannot be split. Create date sections as measurements become available.

Per-assignment external delegation traces are written to `agency/runs/delegation-usage.jsonl` by the runner. Use those trace records to attribute a single external assignment instead of treating a monthly or account total as the cost of one task.

## Daily format

```markdown
## YYYY-MM-DD

### Daily total and usage by role

| Role | Input | Cached input | Output | Coverage |
| --- | ---: | ---: | ---: | --- |
| Total reported | | | | |
| <agent role> | | | | |

### Measurements

| End time and zone | Run ID or action | Agent role | Client and model | Measurement scope | Input | Cached input | Output | Source and measurement ID |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- |
```

- Record actual token counts for a completed turn or measured interval. Use `N/A` for unavailable counters and preserve a reported zero as `0`. Record the interval if it spans multiple turns. Include confirmed reasoning effort in the client and model column when it matters for a comparison. Note any separate cache writes or differences in counter definitions. Keep cached input separate from the input total.
- Match the measurement to the assigned role using the run, task, or client thread. Combine Standard and Advanced agents under their shared role. Use `Orchestrator` for coordination work. If a separately measured turn in the main session performs one role, use that role and mark its scope `main session`. Leave the role `N/A` for mixed or unknown coverage. Session totals without a role breakdown can still contribute to `Total reported`.
- Use the source's measurement ID and scope, or the client, session or report reference, and measured interval together. Preserve a report's role or turn identifier when it lists several measurements. Re-read the date section before saving, skip duplicates, and keep entries from other sessions. For cumulative counters, use a finalized total or verified changes between comparable snapshots. Keep raw reports and command logs outside this file.
- Update the summary for the affected date. For each role, sum comparable, non-overlapping measurements attributed to it. For `Total reported`, use an aggregate when it is known to cover its component measurements. Exclude those components from the total and retain them in the role breakdown. Add other measurements only when their coverage is disjoint. When coverage overlaps ambiguously or counters are incompatible, leave the affected subtotal unavailable or mark it `partial` and state what it covers. Use `N/A` for a missing role breakdown.
