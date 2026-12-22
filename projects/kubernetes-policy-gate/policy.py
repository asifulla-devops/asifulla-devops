"""Offline guardrail for Deployment manifests represented as JSON."""
import argparse
import json
from pathlib import Path

def validate(deployment):
    failures = []
    def require(condition, message):
        if not condition:
            failures.append(message)

    require(deployment.get("apiVersion") == "apps/v1" and deployment.get("kind") == "Deployment",
            "expected apps/v1 Deployment")
    spec = deployment.get("spec", {})
    require(isinstance(spec.get("replicas"), int) and spec.get("replicas", 0) >= 2,
            "at least two replicas")
    pod = spec.get("template", {}).get("spec", {})
    require(pod.get("automountServiceAccountToken") is False, "disable default token mount")
    for setting in ("hostNetwork", "hostPID", "hostIPC"):
        require(pod.get(setting) is not True, f"{setting} is prohibited")
    podsc = pod.get("securityContext", {})
    require(podsc.get("runAsNonRoot") is True, "pod must run as non-root")
    require(podsc.get("seccompProfile", {}).get("type") == "RuntimeDefault",
            "pod requires RuntimeDefault seccomp")
    require(bool(pod.get("containers")), "at least one application container")
    for container in pod.get("containers", []) + pod.get("initContainers", []):
        name = container.get("name", "<unnamed>")
        security = container.get("securityContext", {})
        require(security.get("privileged") is not True, f"{name}: privileged forbidden")
        require(security.get("allowPrivilegeEscalation") is False, f"{name}: block privilege escalation")
        require(security.get("readOnlyRootFilesystem") is True, f"{name}: root filesystem must be read-only")
        require("ALL" in security.get("capabilities", {}).get("drop", []), f"{name}: drop ALL capabilities")
        require(not security.get("capabilities", {}).get("add"), f"{name}: no added capabilities")
        resources = container.get("resources", {})
        for group in ("requests", "limits"):
            for resource in ("cpu", "memory"):
                require(bool(resources.get(group, {}).get(resource)), f"{name}: {group}.{resource} required")
    for container in pod.get("containers", []):
        for probe in ("readinessProbe", "livenessProbe"):
            require(bool(container.get(probe)), f"{container['name']}: {probe} required")
    return failures

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    failures = validate(json.loads(args.manifest.read_text()))
    if failures:
        print("\n".join("DENY: " + f for f in failures))
        raise SystemExit(1)
    print("PASS: deployment guardrail checks")

if __name__ == "__main__":
    main()
