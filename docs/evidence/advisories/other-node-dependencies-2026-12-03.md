# other-node-dependencies restricted-profile advisory assessment — 2026-12-03

Review date: 2026-12-03. Assessment expiry: 2027-01-02T00:00:00+00:00.

## Why this family is present and worker reachability

This Node.js component/package tree comes from the upstream Windmill Community Edition image, which this repository does not own. The worker's report pipeline does not execute Node.js and does not extract untrusted archives; the vulnerable Node/archive-processing paths are outside this restricted workload. For `wont-fix` and `not-fixed` findings, the owner accepts the residual risk until expiry because Grype records no upstream fix.

The worker runs the report pipeline only: it does not execute PHP, Deno, .NET, or Go code; it has no interactive shells; it performs no untrusted archive extraction; and outbound egress is only through the proxy.

A Grype `fixed` finding is assigned `not_affected_restricted_profile` only because its affected behavior is outside this report-only worker profile; this does not mean an available fix was applied or that arbitrary use is safe.

For any component the report pipeline executes and whose Grype fix state is `wont-fix` or `not-fixed`, the upstream fix is unavailable and the owner explicitly accepts the residual risk through the assessment expiry. The disposition does not claim that such an executed component is unreachable.

## Advisory evidence

| CVE | Severity | Grype fix state | Affected component tuples |
| --- | --- | --- | --- |
| GHSA-37g9-w4hg-h9qr | High | fixed | ws@8.22.0 (npm) |

## Approval provenance

Repository owner approval: 2026-12-03. Recorded by GitHub Copilot CLI. This disposition applies only to the assessed daily-dash-worker image identity and restricted report-pipeline profile; it is not a general clean-scan claim.
