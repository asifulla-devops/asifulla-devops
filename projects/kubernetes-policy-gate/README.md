# ☸️ Kubernetes Deployment Policy Gate

An offline, testable example of enforcing production-readiness guardrails before deployment. The inputs are original synthetic Kubernetes Deployment manifests, not employer workloads.

## What is implemented
- Rejects missing resource requests/limits, readiness/liveness probes and fewer than two replicas.
- Rejects privileged containers, privilege escalation, writable root filesystems, host namespaces, implicitly mounted service account tokens and added capabilities.
- Requires non-root pods, RuntimeDefault seccomp and dropping all capabilities.
- Includes a CLI with a nonzero exit status for failed checks and six positive/negative tests.

```sh
python3 -m unittest discover -s tests -v
python3 policy.py fixtures/deployment.json
```

## Delivery design

![kubernetes policy gate architecture with visual symbols and implementation legend](architecture.svg)

### Flowchart

```mermaid
flowchart LR
  A["🔀 Pull request"] --> B["📄 Schema validation"]
  B --> C["🛡️ Offline policy gate"]
  C --> D["🔍 Image scan and SBOM"]
  D --> E["🔀 GitOps PR"]
  E --> F["🚀 Argo CD sync to staging"]
  F --> G["✅ Approved prod rollout"]
```

The policy gate is implemented and unit-tested locally. The diagram depicts the intended pipeline architecture; image scanning, an actual EKS/AKS cluster, Argo CD sync, and production deployments are not executed here. The demo image is a placeholder and the sample only passes this educational policy, not full Kubernetes validation.

## Production extension
Enforce equivalent rules at admission time with a policy engine such as Kyverno or OPA Gatekeeper, plus a controlled exception process. Use namespaces with deny-by-default network policies, workload identity, digest-pinned images, PodDisruptionBudgets and topology spread. Track false positives and review policy changes with application owners. Not a substitute for Kubernetes Pod Security admission.
