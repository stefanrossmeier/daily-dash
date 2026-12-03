# go-stdlib-x-net restricted-profile advisory assessment — 2026-12-03

Review date: 2026-12-03. Assessment expiry: 2027-01-02T00:00:00+00:00.

## Why this family is present and worker reachability

The Go standard-library/module components are present in the upstream Windmill Community Edition image, which this repository does not own. The report pipeline does not execute Go; the vulnerable Go code paths are unreachable in this restricted worker. For `wont-fix` and `not-fixed` findings, the owner accepts residual risk until expiry because Grype records no upstream fix.

The worker runs the report pipeline only: it does not execute PHP, Deno, .NET, or Go code; it has no interactive shells; it performs no untrusted archive extraction; and outbound egress is only through the proxy.

A Grype `fixed` finding is assigned `not_affected_restricted_profile` only because its affected behavior is outside this report-only worker profile; this does not mean an available fix was applied or that arbitrary use is safe.

For any component the report pipeline executes and whose Grype fix state is `wont-fix` or `not-fixed`, the upstream fix is unavailable and the owner explicitly accepts the residual risk through the assessment expiry. The disposition does not claim that such an executed component is unreachable.

## Advisory evidence

| CVE | Severity | Grype fix state | Affected component tuples |
| --- | --- | --- | --- |
| GO-2026-6603 | High | fixed | golang.org/x/net@v0.57.0 (go-module) |
| GO-2026-6610 | High | fixed | golang.org/x/net@v0.57.0 (go-module) |
| GO-2026-6611 | High | fixed | golang.org/x/net@v0.57.0 (go-module) |
| GO-2026-6612 | Critical | fixed | golang.org/x/net@v0.57.0 (go-module) |
| GO-2026-6617 | High | fixed | golang.org/x/net@v0.57.0 (go-module) |

## Approval provenance

Repository owner approval: 2026-12-03. Recorded by GitHub Copilot CLI. This disposition applies only to the assessed daily-dash-worker image identity and restricted report-pipeline profile; it is not a general clean-scan claim.
