# python-libpython restricted-profile advisory assessment — 2026-12-03

Review date: 2026-12-03. Assessment expiry: 2027-01-02T00:00:00+00:00.

## Why this family is present and worker reachability

The Python runtime is used by this repository's report pipeline. Python application dependencies are owned through this repository's dependency lock; the OS Python runtime is supplied by the upstream Windmill CE base image, which this repository does not own. For findings with Grype state `wont-fix` or `not-fixed`, no upstream fix is recorded and the owner accepts the residual risk until expiry; this is not an unreachability claim.

The worker runs the report pipeline only: it does not execute PHP, Deno, .NET, or Go code; it has no interactive shells; it performs no untrusted archive extraction; and outbound egress is only through the proxy.

A Grype `fixed` finding is assigned `not_affected_restricted_profile` only because its affected behavior is outside this report-only worker profile; this does not mean an available fix was applied or that arbitrary use is safe.

For any component the report pipeline executes and whose Grype fix state is `wont-fix` or `not-fixed`, the upstream fix is unavailable and the owner explicitly accepts the residual risk through the assessment expiry. The disposition does not claim that such an executed component is unreachable.

## Advisory evidence

| CVE | Severity | Grype fix state | Affected component tuples |
| --- | --- | --- | --- |
| CVE-2026-115557 | Critical | fixed | python@3.14.8 (binary) |
| CVE-2026-15308 | High | wont-fix | libpython3.13-minimal@3.13.5-2+deb13u5 (deb); libpython3.13-stdlib@3.13.5-2+deb13u5 (deb); python3.13-minimal@3.13.5-2+deb13u5 (deb); python3.13@3.13.5-2+deb13u5 (deb) |
| CVE-2026-19445 | Critical | wont-fix | libpython3.13-minimal@3.13.5-2+deb13u5 (deb); libpython3.13-stdlib@3.13.5-2+deb13u5 (deb); python3.13-minimal@3.13.5-2+deb13u5 (deb); python3.13@3.13.5-2+deb13u5 (deb) |
| CVE-2026-19553 | High | wont-fix | libpython3.13-minimal@3.13.5-2+deb13u5 (deb); libpython3.13-stdlib@3.13.5-2+deb13u5 (deb); python3.13-minimal@3.13.5-2+deb13u5 (deb); python3.13@3.13.5-2+deb13u5 (deb) |
| CVE-2026-7210 | High | wont-fix | libpython3.13-minimal@3.13.5-2+deb13u5 (deb); libpython3.13-stdlib@3.13.5-2+deb13u5 (deb); python3.13-minimal@3.13.5-2+deb13u5 (deb); python3.13@3.13.5-2+deb13u5 (deb) |
| CVE-2026-82049 | High | wont-fix | libpython3.13-minimal@3.13.5-2+deb13u5 (deb); libpython3.13-stdlib@3.13.5-2+deb13u5 (deb); python3.13-minimal@3.13.5-2+deb13u5 (deb); python3.13@3.13.5-2+deb13u5 (deb) |
| GHSA-6655-6qjp-jx7x | High | fixed | soupsieve@2.9.2 (python) |
| GHSA-6q48-6c7w-9gw2 | Critical | fixed | certifi@2026.7.22 (python) |
| GHSA-8988-9cw3-xx77 | High | fixed | urllib3@2.7.0 (python) |
| GHSA-mmhr-3c5m-f64f | High | fixed | soupsieve@2.9.2 (python) |
| GHSA-vxq7-64xx-v4gw | High | fixed | urllib3@2.7.0 (python) |

## Approval provenance

Repository owner approval: 2026-12-03. Recorded by GitHub Copilot CLI. This disposition applies only to the assessed daily-dash-worker image identity and restricted report-pipeline profile; it is not a general clean-scan claim.
