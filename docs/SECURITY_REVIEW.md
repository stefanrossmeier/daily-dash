# Daily security review

[Dependency and container security review](../.github/workflows/security.yml) runs
on changes to security-relevant inputs, pull requests, manual dispatch, and every
day at 06:23 UTC (07:23 CET / 08:23 CEST). GitHub schedules can be delayed.
It requires no provider, deployment or application secrets and makes no LLM calls.

The workflow adapts llm-gateway's static dependency and container review to this
repository. Actions and Syft/Grype scanner images are pinned to immutable identities.
Scanner containers receive a read-only saved image archive, not the Docker socket.
They drop capabilities, run as the runner UID, use a read-only root and temporary
cache, and fetch fresh advisory data on each run. Builds use isolated GitHub runners.
Reports identify the inspected commit, image ID, archive hash, SBOM, scanner version
and advisory database. Independent jobs continue collecting evidence if another fails.

The Python job queries OSV and PyPI for the exact locked registry graph and checks
selected wheel hashes, RECORD integrity, install hooks and native-binary presence
before installing target dependencies. Advisories, known compromised versions,
unreviewed install hooks or collection errors fail the check. The copied audit
script retains its MIT notice in [the accompanying license](security-review-third-party-MIT.txt).
This is static inspection, not proof that arbitrary package code is safe.

The Node job audits the package lock without installing packages or running lifecycle scripts; high/critical advisories fail.

The container job builds the repository's current candidate, produces a CycloneDX
SBOM and scans installed language/OS packages. High/critical advisories fail; lower
severities remain in the artifact. There is no blanket suppression or automatic
fix. Inspect a failure's logs and JSON, validate applicability, then update inputs
or add a narrowly justified, expiring disposition in a separate reviewed change.
Network, scanner or build errors also fail; they never count as a clean security review.

The worker image uses this project's Windmill Dockerfile and build context. It
is scanned locally and never published; no Windmill deployment is started.

Download reports from the Actions run's artifacts (30-day retention). Public
repository Actions logs/artifacts are public; keep private operational evidence
and credentials out of build inputs and reports. These are separate from the
Samson nightly agent reviews and their private review-results repository.

Unlike llm-gateway, this repository has no matching trusted immutable release
manifest/disposition system. The workflow does not copy gateway release IDs,
asset hashes, private profiles or claim release approval.
