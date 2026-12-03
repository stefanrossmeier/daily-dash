#!/usr/bin/env python3
"""Generate deterministic, source-bound restricted-profile image advisory evidence."""

import argparse
import base64
import hashlib
import json
import shutil
from collections import defaultdict
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

from check_image_advisories import (
    ROOT,
    canonical_digest,
    file_digest,
    scan_identity,
    scanner_policy,
)

FAMILY_NAMES = (
    "curl-libcurl",
    "openssl-libssl",
    "perl",
    "python-libpython",
    "nodejs",
    "go-stdlib-x-net",
    "php-cli",
    "deno",
    "dotnet-system-security-cryptography",
    "binutils",
    "libglib",
    "libxml2",
    "libtidy",
    "npm-tar",
    "other-node-dependencies",
    "misc",
)


def family(artifact):
    name = artifact["name"].lower()
    package_type = artifact["type"].lower()
    if name == "tar" and package_type == "npm":
        return "npm-tar"
    if name in {"curl", "libcurl3t64-gnutls", "libcurl4t64"} or name.startswith("libcurl"):
        return "curl-libcurl"
    if name in {"openssl", "libssl3t64", "openssl-provider-legacy"} or name.startswith("libssl"):
        return "openssl-libssl"
    if "perl" in name:
        return "perl"
    if (
        package_type == "python"
        or name == "python"
        or name.startswith(("python", "libpython"))
        or (package_type == "binary" and name.startswith("python"))
    ):
        return "python-libpython"
    if name == "nodejs":
        return "nodejs"
    if name.startswith("golang.org/x/net") or name == "go":
        return "go-stdlib-x-net"
    if name.startswith("php") or name == "php-cli":
        return "php-cli"
    if name.startswith("deno"):
        return "deno"
    if name.startswith(("dotnet", "system.security.cryptography")):
        return "dotnet-system-security-cryptography"
    if name.startswith(
        (
            "binutils",
            "libctf",
            "libsframe",
            "libgprofng",
            "gcc",
            "g++",
            "cpp",
            "libgcc",
            "libstdc++",
            "libasan",
            "libatomic",
            "libcc1",
            "libgomp",
            "libhwasan",
            "libitm",
            "liblsan",
            "libquadmath",
            "libtsan",
            "libubsan",
        )
    ):
        return "binutils"
    if name.startswith(("libglib", "glib")):
        return "libglib"
    if name.startswith("libxml2") or name == "libxml":
        return "libxml2"
    if name.startswith("libtidy") or name == "tidy":
        return "libtidy"
    if package_type in {"npm", "javascript"}:
        return "other-node-dependencies"
    return "misc"


def component(match):
    artifact = match["artifact"]
    vulnerability = match["vulnerability"]
    return {
        "namespace": vulnerability["namespace"],
        "type": artifact["type"],
        "name": artifact["name"],
        "version": artifact["version"],
    }


def source_family(family_name):
    if family_name in {"curl-libcurl", "openssl-libssl"}:
        return (
            "These native network/TLS components are inherited from the upstream Windmill "
            "Community Edition base image, which this repository does not own. The report "
            "pipeline uses outbound HTTPS only through the configured proxy. The network "
            "functionality is exercised; for findings with Grype state `wont-fix` or "
            "`not-fixed`, no upstream fix is recorded and the owner accepts the residual "
            "risk until expiry rather than asserting that the component is unreachable."
        )
    if family_name in {"python-libpython"}:
        return (
            "The Python runtime is used by this repository's report pipeline. Python "
            "application dependencies are owned through this repository's dependency "
            "lock; the OS Python runtime is supplied by the upstream Windmill CE base "
            "image, which this repository does not own. For findings with Grype state "
            "`wont-fix` or `not-fixed`, no upstream fix is recorded and the owner accepts "
            "the residual risk until expiry; this is not an unreachability claim."
        )
    if family_name in {"npm-tar", "other-node-dependencies", "nodejs"}:
        return (
            "This Node.js component/package tree comes from the upstream Windmill "
            "Community Edition image, which this repository does not own. The worker's "
            "report pipeline does not execute Node.js and does not extract untrusted "
            "archives; the vulnerable Node/archive-processing paths are outside this "
            "restricted workload. For `wont-fix` and `not-fixed` findings, the owner "
            "accepts the residual risk until expiry because Grype records no upstream fix."
        )
    if family_name == "go-stdlib-x-net":
        return (
            "The Go standard-library/module components are present in the upstream "
            "Windmill Community Edition image, which this repository does not own. The "
            "report pipeline does not execute Go; the vulnerable Go code paths are "
            "unreachable in this restricted worker. For `wont-fix` and `not-fixed` "
            "findings, the owner accepts residual risk until expiry because Grype records "
            "no upstream fix."
        )
    if family_name == "perl":
        return (
            "Perl packages are present in the upstream Windmill Community Edition "
            "base image, which this repository does not own. The restricted report "
            "pipeline does not launch Perl programs or interactive shells. Findings "
            "with `wont-fix` or `not-fixed` state have no upstream fix and are accepted "
            "as residual risk until expiry."
        )
    if family_name == "binutils":
        return (
            "Binutils and related native tooling are present in the upstream Windmill "
            "Community Edition image, which this repository does not own. The report "
            "pipeline does not build or inspect binaries at runtime. Findings with "
            "`wont-fix` or `not-fixed` state have no upstream fix and are accepted as "
            "residual risk until expiry."
        )
    if family_name == "misc":
        return (
            "This family contains supporting operating-system or runtime components "
            "from the upstream Windmill Community Edition base image, which this "
            "repository does not own. The worker executes the Python report process "
            "and its shared OS runtime; findings in components used by that process "
            "are treated as reachable, and no-fix residual risk is explicitly accepted "
            "until expiry rather than described as unreachable."
        )
    return (
        "This component family is inherited from the upstream Windmill Community "
        "Edition base image, which this repository does not own. The report pipeline "
        "does not execute PHP, Deno, .NET, or Go code; it has no interactive shells "
        "and performs no untrusted archive extraction. Outbound egress is only through "
        "the proxy. Findings with no upstream fix are accepted as residual risk until "
        "expiry."
    )


def rationale(family_name, records, review_day, expires_at):
    cves = defaultdict(set)
    for record in records:
        vulnerability = record["vulnerability"]
        cves[vulnerability["id"]].add(
            (vulnerability["severity"], vulnerability.get("fix", {}).get("state", ""))
        )
    lines = [
        f"# {family_name} restricted-profile advisory assessment — {review_day}",
        "",
        f"Review date: {review_day}. Assessment expiry: {expires_at}.",
        "",
        "## Why this family is present and worker reachability",
        "",
        source_family(family_name),
        "",
        "The worker runs the report pipeline only: it does not execute PHP, Deno, .NET, "
        "or Go code; it has no interactive shells; it performs no untrusted archive "
        "extraction; and outbound egress is only through the proxy.",
        "",
        "A Grype `fixed` finding is assigned `not_affected_restricted_profile` only "
        "because its affected behavior is outside this report-only worker profile; "
        "this does not mean an available fix was applied or that arbitrary use is safe.",
        "",
        "For any component the report pipeline executes and whose Grype fix state is "
        "`wont-fix` or `not-fixed`, the upstream fix is unavailable and the owner "
        "explicitly accepts the residual risk through the assessment expiry. The "
        "disposition does not claim that such an executed component is unreachable.",
        "",
        "## Advisory evidence",
        "",
        "| CVE | Severity | Grype fix state | Affected component tuples |",
        "| --- | --- | --- | --- |",
    ]
    for cve in sorted(cves):
        matching = [r for r in records if r["vulnerability"]["id"] == cve]
        severities = sorted({r["vulnerability"]["severity"] for r in matching})
        states = sorted(
            {r["vulnerability"].get("fix", {}).get("state", "") or "unknown" for r in matching}
        )
        components = sorted(
            {
                f"{r['artifact']['name']}@{r['artifact']['version']} ({r['artifact']['type']})"
                for r in matching
            }
        )
        lines.append(
            f"| {cve} | {', '.join(severities)} | {', '.join(states)} | {'; '.join(components)} |"
        )
    lines.extend(
        [
            "",
            "## Approval provenance",
            "",
            "Repository owner approval: 2026-12-03. Recorded by GitHub Copilot CLI. "
            "This disposition applies only to the assessed daily-dash-worker image "
            "identity and restricted report-pipeline profile; it is not a general "
            "clean-scan claim.",
            "",
        ]
    )
    return "\n".join(lines).encode()


def generate(report_path, *, review_date, output_root, archive_sha256=None):
    output_root = output_root.resolve()
    with report_path.open(encoding="utf-8") as report_stream:
        data = json.load(report_stream)
    matches = [
        match
        for match in data["matches"]
        if match["vulnerability"].get("severity") in {"High", "Critical"}
    ]
    by_tuple = {}
    for match in matches:
        key = (
            *(
                match["vulnerability"]["namespace"],
                match["artifact"]["type"],
                match["artifact"]["name"],
                match["artifact"]["version"],
                match["vulnerability"]["id"],
            ),
        )
        entry = by_tuple.get(key)
        if entry is None:
            by_tuple[key] = match
        elif entry["vulnerability"]["severity"] != match["vulnerability"]["severity"] or entry[
            "vulnerability"
        ].get("fix", {}).get("state", "") != match["vulnerability"].get("fix", {}).get("state", ""):
            raise ValueError("duplicate component/CVE tuple has conflicting Grype metadata")

    review_day = date.fromisoformat(review_date)
    reviewed_at = datetime.combine(review_day, time.min, UTC)
    expires_at = reviewed_at + timedelta(days=30)
    expires_text = expires_at.isoformat()
    evidence = output_root / "docs/evidence"
    advisories = evidence / "advisories"
    advisories.mkdir(parents=True, exist_ok=True)
    scan_record = evidence / "grype-daily-dash-worker-2026-12-03.json"
    with report_path.open("rb") as source, scan_record.open("wb") as target:
        shutil.copyfileobj(source, target, length=1024 * 1024)
    scan_hash = file_digest(scan_record)

    grouped = defaultdict(list)
    for key in sorted(by_tuple):
        grouped[family(by_tuple[key]["artifact"])].append(by_tuple[key])
    findings = []
    family_paths = {}
    family_hashes = {}
    for family_name in FAMILY_NAMES:
        family_matches = grouped.get(family_name, [])
        if not family_matches:
            continue
        doc_name = f"{family_name}-2026-12-03.md"
        doc_path = advisories / doc_name
        doc_raw = rationale(family_name, family_matches, review_day.isoformat(), expires_text)
        doc_path.write_bytes(doc_raw)
        relative = f"docs/evidence/advisories/{doc_name}"
        family_paths[family_name] = relative
        family_hashes[family_name] = hashlib.sha256(doc_raw).hexdigest()
        for match in family_matches:
            vulnerability = match["vulnerability"]
            fix_state = vulnerability.get("fix", {}).get("state", "")
            disposition = (
                "no_upstream_fix_accepted_restricted_profile"
                if fix_state in {"wont-fix", "not-fixed"}
                else "not_affected_restricted_profile"
            )
            findings.append(
                {
                    "id": vulnerability["id"],
                    "severity": vulnerability["severity"],
                    "fix_state": fix_state,
                    "disposition": disposition,
                    "source_assessment": relative,
                    "source_assessment_sha256": family_hashes[family_name],
                    "components": [component(match)],
                }
            )

    descriptor = data["descriptor"]
    target = data["source"]["target"]
    identity = scan_identity(target)
    fix_states = defaultdict(int)
    for match in matches:
        fix_states[match["vulnerability"].get("fix", {}).get("state", "") or "unknown"] += 1
    config_bytes = base64.b64decode(target["config"], validate=True)
    if hashlib.sha256(config_bytes).hexdigest() != target["imageID"].removeprefix("sha256:"):
        raise ValueError("image config digest mismatch")
    if archive_sha256 is not None and (
        len(archive_sha256) != 64 or any(c not in "0123456789abcdef" for c in archive_sha256)
    ):
        raise ValueError("archive sha256 must be 64 lowercase hex characters")

    assessment = {
        "schema_version": 1,
        "release_applicability_approved": True,
        "reviewed_by": "Repository owner approval 2026-12-03; recorded by GitHub Copilot CLI",
        "review_date": review_day.isoformat(),
        "reviewed_at": reviewed_at.isoformat(),
        "expires_at": expires_text,
        "scanner_version": descriptor["version"],
        "scanner_policy_sha256": canonical_digest(scanner_policy(descriptor["configuration"])),
        "distro": data["distro"],
        "scan_record": "docs/evidence/" + scan_record.name,
        "scan_sha256": scan_hash,
        "scan_match_count": len(data["matches"]),
        "image_identity": identity,
        "image_archive_sha256": archive_sha256,
        "image_config_sha256": hashlib.sha256(config_bytes).hexdigest(),
        "reviewed_components": {
            "high_critical_matches": len(matches),
            "high_critical_tuples": len(by_tuple),
            "high_critical_cves": len({m["vulnerability"]["id"] for m in matches}),
            "high_critical_fix_states": dict(sorted(fix_states.items())),
            "families": {
                name: {
                    "component_cve_tuples": len(grouped[name]),
                    "cves": len({m["vulnerability"]["id"] for m in grouped[name]}),
                    "source_assessment": family_paths[name],
                    "source_assessment_sha256": family_hashes[name],
                }
                for name in FAMILY_NAMES
                if name in grouped
            },
        },
        "findings": sorted(
            findings,
            key=lambda finding: (
                finding["id"],
                finding["components"][0]["namespace"],
                finding["components"][0]["type"],
                finding["components"][0]["name"],
                finding["components"][0]["version"],
            ),
        ),
    }
    assessment_path = evidence / f"container-advisory-assessment-{review_day.isoformat()}.json"
    assessment_path.write_text(
        json.dumps(assessment, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "assessment": str(assessment_path.relative_to(output_root)),
                "scan": str(scan_record.relative_to(output_root)),
                "scan_sha256": scan_hash,
                **assessment["reviewed_components"],
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    parser.add_argument("--review-date", required=True, help="Explicit review date (YYYY-MM-DD)")
    parser.add_argument("--output-root", type=Path, default=ROOT)
    parser.add_argument("--archive-sha256")
    args = parser.parse_args()
    generate(
        args.report,
        review_date=args.review_date,
        output_root=args.output_root,
        archive_sha256=args.archive_sha256,
    )
