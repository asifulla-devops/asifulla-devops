# 🔒 Secure Release Gate
A small, runnable policy component for a DevSecOps delivery pipeline. Parses Trivy-shaped synthetic JSON reports and fails closed on invalid reports or blocking findings. It never patches or deploys anything.

## Run
```sh
python3 -m unittest discover -s tests -v
python3 gate.py fixtures/passed-scan.json
python3 gate.py fixtures/failed-scan.json  # exits 1
```
Exit codes: 0 = no blocking findings, 1 = findings requiring review, 2 = invalid or unavailable report.

## Reference CI/CD architecture

![secure release gate architecture with visual symbols and implementation legend](architecture.svg)

### End-to-end resource and data flow

```mermaid
flowchart TD
  DEV["👨‍💻 Developer"] --> GIT["🔀 GitHub pull request"]
  GIT --> CI["⚙️ GitHub Actions"]
  CI --> TEST["🧪 Unit tests"]
  TEST --> SAST["🔎 SonarQube SAST"]
  SAST --> SCA["🛡️ Snyk SCA"]
  SCA --> LEAK["🔐 Gitleaks secret scan"]
  LEAK --> BUILD["🐳 Docker BuildKit"]
  BUILD --> SCAN["🔍 Trivy image JSON"]
  SCAN --> GATE["🐍 Python release policy"]
  GATE -->|Pass| SBOM["📋 Syft SBOM"]
  GATE -->|Fail| STOP["⛔ Stop and remediate"]
  SBOM --> ECR["📦 Amazon ECR registry"]
  ECR --> SIGN["🔏 Cosign sign / attest digest"]
  SIGN --> PR["🔀 GitOps staging PR referencing digest"]
  PR --> ARGO["🐙 Argo CD"]
  ARGO --> STAGE["☸️ EKS non-production"]
  ECR -. same image digest .-> STAGE
  STAGE --> DAST["🧪 OWASP ZAP DAST + smoke"]
  DAST --> APPROVE["✅ Change approval"]
  APPROVE --> PROD["☸️ Argo CD production sync / EKS"]
  ECR -. same digest .-> PROD
  PROD --> MON["📈 Prometheus/Grafana · CloudWatch/Datadog"]
  MON -->|Health criteria fail| ROLLBACK["↩️ Revert GitOps commit"]
  classDef tested fill:#e6fbf3,stroke:#0a9f76,stroke-width:3px
  class GATE tested
```

The gate and test fixtures are implemented. Other stages are design choices, not executed integration tests. A production workflow must also verify scanner exit status and database freshness, use immutable image digests, pin trusted actions, retain evidence, and require review of time-limited risk exceptions. For container images the scan and signing must use the same digest. Never expose CI deployment credentials to untrusted forks.


[Technology icon sources and usage notes](../../ICON_SOURCES.md).
