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

### End-to-end resource and data flow

```mermaid
flowchart TD
  DEV["👨‍💻 Developer PR · GitHub"] --> CI["⚙️ GitHub Actions · OIDC"]
  CI --> TF["🧱 Terraform plan / approval / apply"]
  TF -. remote state .-> S3["🪣 Amazon S3"]
  TF -. identity .-> IAM["🔑 IAM roles"]
  TF --> VPC["☁️ Amazon VPC · public and private subnets"]
  subgraph AZS["AWS VPC · two availability zones"]
    ALB["🔀 Application Load Balancer + WAF"]
    subgraph PRIVATE["Private subnets"]
      EKS["☸️ Amazon EKS managed node groups"]
      SVC["🔗 Kubernetes Ingress / Service"]
      PODS["📦 Application pods · HPA / PDB / probes"]
      ALB --> SVC --> PODS
      EKS -. hosts .-> PODS
    end
  end
  VPC -. provisions .-> EKS
  USER["🌍 Users"] --> DNS["🌐 Route 53"] --> ALB
  ACM["🔒 ACM certificate"] -. attached .-> ALB
  SM["🔑 Secrets Manager"] -. workload identity .-> PODS
  DEV --> BUILD["🐳 Docker build"]
  BUILD --> GATE["🛡️ Python Kubernetes manifest gate"]
  GATE --> SCAN["🔍 Trivy image scan"]
  SCAN --> ECR["📦 ECR immutable digest"]
  SCAN --> GITOPS["🔀 GitOps PR · pinned digest"]
  GITOPS --> ARGO["🐙 Argo CD"]
  ARGO --> EKS
  ECR -. image pull .-> PODS
  PODS --> OBS["📈 Prometheus / Grafana / Datadog / CloudWatch"]
  classDef tested fill:#e6fbf3,stroke:#0a9f76,stroke-width:3px
  class GATE tested
```

The policy gate is implemented and unit-tested locally. The diagram depicts the intended pipeline architecture; image scanning, an actual EKS/AKS cluster, Argo CD sync, and production deployments are not executed here. The demo image is a placeholder and the sample only passes this educational policy, not full Kubernetes validation.

### Azure AKS alternative (separate reference architecture)

![Azure AKS architecture with resource icons](architecture-azure.svg)

```mermaid
flowchart TD
  DEV["🔀 Developer / GitHub"] --> CI["⚙️ GitHub Actions OIDC"]
  CI --> TF["🧱 Terraform"]
  TF -. remote state .-> BLOB["🪣 Azure Blob Storage"]
  TF -. identity .-> ID["🔑 Microsoft Entra ID / RBAC"]
  TF --> VN["☁️ Azure VNet + NSGs"]
  VN -. provisions .-> AKS["☸️ Private AKS / node pools"]
  USER["🌍 User"] --> DNS["🌐 Azure DNS"] --> GW["🛡️ Application Gateway WAF + HTTPS"]
  subgraph PRIV["Azure VNet private AKS subnets"]
    GW --> SERVICE["🔗 Kubernetes ingress and service"]
    SERVICE --> POD["📦 Pods / HPA / PDB / probes"]
    AKS -. hosts .-> POD
  end
  KV["🔐 Azure Key Vault"] -. workload identity .-> POD
  DEV --> DOCKER["🐳 Docker build"]
  DOCKER --> GATE["🛡️ Offline manifest gate"]
  GATE --> SCAN["🔍 Trivy scan"]
  SCAN --> ACR["📦 Azure Container Registry"]
  SCAN --> PR["🔀 GitOps digest PR"]
  PR --> ARGO["🐙 Argo CD"]
  ARGO --> AKS
  ACR -. image pull .-> POD
  POD --> OBS["📈 Azure Monitor / Log Analytics / Prometheus / Grafana"]
  classDef tested fill:#e6fbf3,stroke:#0a9f76,stroke-width:3px
  class GATE tested
```

The diagrams show independent AWS and Azure alternatives, not two simultaneously deployed environments.

## Production extension
Enforce equivalent rules at admission time with a policy engine such as Kyverno or OPA Gatekeeper, plus a controlled exception process. Use namespaces with deny-by-default network policies, workload identity, digest-pinned images, PodDisruptionBudgets and topology spread. Track false positives and review policy changes with application owners. Not a substitute for Kubernetes Pod Security admission.


[Technology icon sources and usage notes](../../ICON_SOURCES.md).
