# curl-libcurl restricted-profile advisory assessment — 2026-12-03

Review date: 2026-12-03. Assessment expiry: 2027-01-02T00:00:00+00:00.

## Why this family is present and worker reachability

These native network/TLS components are inherited from the upstream Windmill Community Edition base image, which this repository does not own. The report pipeline uses outbound HTTPS only through the configured proxy. The network functionality is exercised; for findings with Grype state `wont-fix` or `not-fixed`, no upstream fix is recorded and the owner accepts the residual risk until expiry rather than asserting that the component is unreachable.

The worker runs the report pipeline only: it does not execute PHP, Deno, .NET, or Go code; it has no interactive shells; it performs no untrusted archive extraction; and outbound egress is only through the proxy.

A Grype `fixed` finding is assigned `not_affected_restricted_profile` only because its affected behavior is outside this report-only worker profile; this does not mean an available fix was applied or that arbitrary use is safe.

For any component the report pipeline executes and whose Grype fix state is `wont-fix` or `not-fixed`, the upstream fix is unavailable and the owner explicitly accepts the residual risk through the assessment expiry. The disposition does not claim that such an executed component is unreachable.

## Advisory evidence

| CVE | Severity | Grype fix state | Affected component tuples |
| --- | --- | --- | --- |
| CVE-2026-10536 | Critical | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-107928 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-107929 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-11856 | Critical | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-12064 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-13608 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-18924 | Critical | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-19931 | Critical | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-80229 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-80230 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-80255 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-82209 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-86409 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-86410 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-86414 | Critical | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-87862 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-87863 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-87864 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-87865 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-8926 | Critical | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-8932 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-9079 | Critical | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-9080 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-92386 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-92387 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-92388 | Critical | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-92389 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-92390 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-92391 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-94266 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |
| CVE-2026-9545 | High | wont-fix | curl@8.14.1-2+deb13u7 (deb); libcurl3t64-gnutls@8.14.1-2+deb13u7 (deb); libcurl4t64@8.14.1-2+deb13u7 (deb) |

## Approval provenance

Repository owner approval: 2026-12-03. Recorded by GitHub Copilot CLI. This disposition applies only to the assessed daily-dash-worker image identity and restricted report-pipeline profile; it is not a general clean-scan claim.
