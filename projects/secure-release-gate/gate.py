"""Fail-closed gate for the Trivy JSON vulnerability report format."""
import argparse
import json
from pathlib import Path

BLOCK = {"CRITICAL", "HIGH"}

def evaluate(report):
    if report.get("SchemaVersion") != 2 or not isinstance(report.get("Results"), list) or not report["Results"]:
        raise ValueError("missing or unsupported scan results")
    blockers = []
    for result in report["Results"]:
        if not isinstance(result, dict):
            raise ValueError("invalid scan result")
        target = result.get("Target")
        if not isinstance(target, str) or not target.strip():
            raise ValueError("scan result has no target")
        vulnerabilities = result.get("Vulnerabilities")
        if vulnerabilities is None:
            continue
        if not isinstance(vulnerabilities, list):
            raise ValueError("invalid vulnerability data")
        for finding in vulnerabilities:
            severity = finding.get("Severity")
            ident = finding.get("VulnerabilityID")
            package = finding.get("PkgName")
            if severity not in {"CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN"} or not ident or not package:
                raise ValueError("invalid vulnerability record")
            if severity in BLOCK or severity == "UNKNOWN":
                blockers.append((target, ident, package, severity))
    return sorted(set(blockers))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        blockers = evaluate(json.loads(args.report.read_text()))
    except (OSError, ValueError, TypeError) as exc:
        print(f"DENY: {exc}")
        raise SystemExit(2)
    for target, ident, package, severity in blockers:
        print(f"DENY: {target} {ident} {package} {severity}")
    if blockers:
        raise SystemExit(1)
    print("PASS: no blocking vulnerabilities")

if __name__ == "__main__":
    main()
