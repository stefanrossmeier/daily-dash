# Nightly security inspection

[Security inspection](../.github/workflows/security.yml) has one automatic run
every night at **03:29 Europe/Berlin**, with timezone-aware scheduling.
Manual dispatch is available for operator retries. Pushes and pull requests do
not start extra full inspections; regular CI continues on its configured events.
GitHub may delay scheduled starts. No deployment secrets, model calls or Telegram
sends are needed.

Configure GitHub Actions email notifications to **Only notify for failed workflows**
to receive failure emails.

## Policy

The image gate blocks **fixable High/Critical** findings. It also blocks High/Critical
findings with an unknown fix state, an inconsistent fixed-version list, invalid
scan identity, stale/invalid advisory databases, filtered reports or scanner errors.
A new upstream fix therefore turns a previously unfixed finding into a blocker.

High/Critical findings marked `not-fixed` or `wont-fix` with no fixed version remain
**unresolved**. They are counted in the Actions summary and retained in full in
`image-advisories.json` and `image-policy.json`. Passing this policy does not declare
them harmless, approve deployment/release, or assert a clean image. Lower severities
also remain in the raw report. This policy was selected by the repository operator
on 2026-12-05; it replaces the previous all-findings threshold and unused broad
"restricted profile" disposition records. The prior records remain in Git history.

## Collection and enforcement

Builds record the source revision, image ID and archive hash. Pinned Syft produces
a full SBOM. Pinned Grype scans an image archive with fresh advisory data and no
project ignore rules, VEX or severity/fix filtering. Scanner containers run without
the Docker socket, with a read-only root, dropped capabilities, temporary cache
and the runner UID. Grype's default indirect kernel-header exclusions are retained
and validated; they are not project-specific advisory waivers.

The raw scanner must succeed. A separate `scripts/check_container_scan.py` step
validates its identity, freshness and image ID, enforces policy and writes the
summary. Independent jobs continue collecting evidence when another job fails.
Reports are Actions artifacts retained for 30 days; scanner/build/network errors
never count as a successful review. Keep private runtime evidence and credentials
out of public build inputs and artifacts.

## Locked dependencies and application workers

OSV/PyPI and static wheel hash/RECORD/hook checks cover the exact committed Python
lock before installation. Known compromised packages, High/Critical or unknown-severity Python advisories,
unreviewed install hooks and incomplete collection fail that job. Static review
never imports target packages and does not certify their behavior. The copied audit
retains its [MIT notice](security-review-third-party-MIT.txt).

The dedicated application worker defaults to digest-pinned Windmill 1.899.0 and
applies APT security updates. It removes unused AWS/Kubernetes/crane/npm tools and
bundled example dependency caches rather than declaring their vulnerabilities
unreachable. Windmill, nsjail, bash, uv, Python, Git and application dependencies
remain. These are specialized shell/Python workers, not general multi-language
Windmill workers. Do not assign arbitrary tooling jobs to their application tags.

`WM_WORKER_IMAGE` explicitly overrides the application-worker base; `WM_IMAGE`
continues to select the server/general-worker image. Previously the deployment's
`WM_IMAGE` silently overrode the newer Dockerfile default, so CI scanned a different
base from the deployed application worker. The new separate setting avoids that
mismatch; an override still requires its own build/scan verification.

The Node tooling job audits the exact package lock without installing packages or
running package scripts. Windmill CLI is pinned to 1.899.0. Python security updates
include certifi, soupsieve, setuptools and urllib3; the exact coverage startup hook
and required setuptools distutils shim are hash-reviewed in `audit_lock.py`.

Governance uses `workflow_run` after `CI`, with its inline code loaded from the
trusted default branch. It never checks out or executes PR code or downloads PR
artifacts. This avoids GitHub's default public-repository restriction on
`pull_request_target` without enabling that privileged trigger. Manual dispatch
still reconciles open PRs; status/label writes do not enable automatic merging.

## Scanner resource isolation

Scanner extraction and advisory databases use a private, disk-backed temporary
directory under `RUNNER_TEMP` (or `/var/tmp`), removed after each invocation.
Each scanner is limited to 2 GiB memory, no additional swap, one CPU and 256 PIDs.
The root remains read-only and the Docker socket is never mounted. Resource-limit
or scanner failures fail the job; they never become a clean result.

Do not run full-image security scans on a production host. Use the isolated CI
runners and deploy their validated inputs. In particular, never put large image
extraction/database scratch in unrestricted tmpfs: it consumes host RAM and can
trigger global OOM kills. Container limits are required even for one-off scans.

The Python advisory job explicitly uses the same High/Critical threshold.
It resolves each OSV/PyPI advisory ID against current primary OSV severity metadata;
missing/unknown severity or collection errors fail closed. Lower-severity advisories
remain in the report and summary. Known compromised versions, wheel integrity
failures and unreviewed install hooks always block regardless of severity. The
standalone audit defaults to the stricter `any` threshold unless explicitly set.
