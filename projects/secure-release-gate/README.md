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

### Flowchart

```mermaid
flowchart LR
  A["🔀 Commit"] --> B["🧪 Unit tests and SAST"]
  B --> C["🔐 SCA and secret scan"]
  C --> D["📦 Container build"]
  D --> E["🔍 Trivy image scan"]
  E --> F["🛡️ Release gate"]
  F --> G["📋 SBOM and signing"]
  G --> H["🚀 Non-prod GitOps deploy"]
  H --> I["🧪 DAST and smoke tests"]
  I --> J["✅ Production change approval"]
```

The gate and test fixtures are implemented. Other stages are design choices, not executed integration tests. A production workflow must also verify scanner exit status and database freshness, use immutable image digests, pin trusted actions, retain evidence, and require review of time-limited risk exceptions. For container images the scan and signing must use the same digest. Never expose CI deployment credentials to untrusted forks.
