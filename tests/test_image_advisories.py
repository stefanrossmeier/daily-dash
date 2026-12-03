import base64
import hashlib
import json
import runpy
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CHECKER = runpy.run_path(str(ROOT / "scripts/check_image_advisories.py"))


def build_evidence(
    tmp_path,
    *,
    state="wont-fix",
    disposition="no_upstream_fix_accepted_restricted_profile",
):
    config = {
        "architecture": "amd64",
        "os": "linux",
        "rootfs": {"diff_ids": ["sha256:" + "1" * 64]},
        "config": {"User": "10001"},
    }
    config_raw = json.dumps(config, separators=(",", ":")).encode()
    image_id = hashlib.sha256(config_raw).hexdigest()
    target = {
        "config": base64.b64encode(config_raw).decode(),
        "imageID": "sha256:" + image_id,
        "manifestDigest": "sha256:" + "2" * 64,
        "architecture": "amd64",
        "os": "linux",
    }
    policy = {
        "distro": "",
        "only-fixed": False,
        "only-notfixed": False,
        "ignore-wontfix": "",
        "ignore": [],
        "exclude": [],
        "search": {},
        "match": {},
        "externalSources": {},
        "by-cve": False,
        "show-suppressed": False,
        "include-matcher-suppressions": False,
        "vex-documents": [],
        "vex-add": [],
        "match-upstream-kernel-headers": False,
        "db": {"validate-by-hash-on-start": True, "validate-age": True},
    }
    now = datetime(2026, 12, 3, 12, tzinfo=UTC)
    scan = {
        "descriptor": {
            "name": "grype",
            "version": "0.121.3",
            "timestamp": now.isoformat(),
            "configuration": policy,
            "db": {"status": {"valid": True, "built": now.isoformat()}},
        },
        "distro": {"name": "debian", "version": "13.8", "idLike": []},
        "ignoredMatches": [],
        "source": {"type": "image", "target": target},
        "matches": [
            {
                "artifact": {
                    "type": "deb",
                    "name": "curl",
                    "version": "8.14.1",
                },
                "vulnerability": {
                    "namespace": "debian:distro:debian:13",
                    "id": "CVE-2099-0001",
                    "severity": "High",
                    "fix": {"state": state},
                },
            }
        ],
    }
    evidence_dir = tmp_path / "docs/evidence"
    evidence_dir.mkdir(parents=True)
    report_path = evidence_dir / "grype.json"
    report_path.write_text(json.dumps(scan))
    scan_hash = hashlib.sha256(report_path.read_bytes()).hexdigest()
    identity = CHECKER["scan_identity"](target)
    rationale_dir = tmp_path / "docs/evidence/advisories"
    rationale_dir.mkdir(parents=True)
    rationale_path = rationale_dir / "family.md"
    rationale_path.write_text("Rationale for CVE-2099-0001\n")
    rationale_hash = hashlib.sha256(rationale_path.read_bytes()).hexdigest()
    findings = []
    if disposition is not None:
        findings.append(
            {
                "id": "CVE-2099-0001",
                "severity": "High",
                "fix_state": state,
                "disposition": disposition,
                "source_assessment": "docs/evidence/advisories/family.md",
                "source_assessment_sha256": rationale_hash,
                "components": [
                    {
                        "namespace": "debian:distro:debian:13",
                        "type": "deb",
                        "name": "curl",
                        "version": "8.14.1",
                    }
                ],
            }
        )
    assessment = {
        "schema_version": 1,
        "release_applicability_approved": True,
        "reviewed_by": "owner",
        "review_date": "2026-12-03",
        "reviewed_at": now.isoformat(),
        "expires_at": (now + timedelta(days=30)).isoformat(),
        "scanner_version": "0.121.3",
        "scanner_policy_sha256": CHECKER["canonical_digest"](CHECKER["scanner_policy"](policy)),
        "distro": scan["distro"],
        "scan_record": "docs/evidence/grype.json",
        "scan_sha256": scan_hash,
        "scan_match_count": len(scan["matches"]),
        "image_identity": identity,
        "findings": findings,
    }
    assessment_path = tmp_path / "assessment.json"
    assessment_path.write_text(json.dumps(assessment))
    return report_path, assessment_path, assessment, scan, now, rationale_path


@pytest.mark.parametrize(
    ("state", "disposition"),
    [
        ("not-fixed", "no_upstream_fix_accepted_restricted_profile"),
        ("fixed", "not_affected_restricted_profile"),
    ],
)
def test_both_dispositions_are_accepted_for_compatible_fix_states(
    tmp_path, state, disposition, capsys
):
    report, assessment_path, _, _, now, _ = build_evidence(
        tmp_path, state=state, disposition=disposition
    )
    CHECKER["check"](
        report,
        assessment=assessment_path,
        profile=assessment_path,
        root=tmp_path,
        now=now,
    )
    assert '"high_critical_tuples": 1' in capsys.readouterr().out


def test_fixed_finding_cannot_be_accepted_as_no_upstream_fix(tmp_path):
    report, assessment_path, _, _, now, _ = build_evidence(
        tmp_path, state="fixed", disposition="no_upstream_fix_accepted_restricted_profile"
    )
    with pytest.raises(SystemExit, match="no-upstream-fix"):
        CHECKER["check"](
            report,
            assessment=assessment_path,
            profile=assessment_path,
            root=tmp_path,
            now=now,
        )


def test_undispositioned_cve_is_rejected(tmp_path):
    report, assessment_path, _, _, now, _ = build_evidence(tmp_path, disposition=None)
    with pytest.raises(SystemExit, match="undispositioned"):
        CHECKER["check"](
            report,
            assessment=assessment_path,
            profile=assessment_path,
            root=tmp_path,
            now=now,
        )


def test_profile_image_id_must_match_scanned_image(tmp_path):
    report, assessment_path, assessment, _, now, _ = build_evidence(tmp_path)
    profile = dict(assessment)
    profile["image_id"] = "sha256:" + "3" * 64
    profile["image_runtime_identity_sha256"] = "sha256:" + "4" * 64
    profile_path = tmp_path / "profile.json"
    profile_path.write_text(json.dumps(profile))

    with pytest.raises(SystemExit, match="scan image identity"):
        CHECKER["check"](
            report,
            assessment=assessment_path,
            profile=profile_path,
            root=tmp_path,
            now=now,
        )


def test_expired_assessment_is_rejected(tmp_path):
    report, assessment_path, assessment, _, now, _ = build_evidence(tmp_path)
    assessment["expires_at"] = (now - timedelta(seconds=1)).isoformat()
    assessment_path.write_text(json.dumps(assessment))
    with pytest.raises(SystemExit, match="expired"):
        CHECKER["check"](
            report,
            assessment=assessment_path,
            profile=assessment_path,
            root=tmp_path,
            now=now,
        )


def test_tampered_source_doc_hash_is_rejected(tmp_path):
    report, assessment_path, _, _, now, source_path = build_evidence(tmp_path)
    source_path.write_text("changed rationale")
    with pytest.raises(SystemExit, match="source hash mismatch"):
        CHECKER["check"](
            report,
            assessment=assessment_path,
            profile=assessment_path,
            root=tmp_path,
            now=now,
        )
