# 🤖 Secure AI Tool Access Lab

A runnable educational example of the authorization boundary behind a read-only AI assistant or Model Context Protocol (MCP) service. Uses only original synthetic data.

## Reference architecture

![ai tool access lab architecture with visual symbols and implementation legend](architecture.svg)

### End-to-end resource and data flow

```mermaid
flowchart TD
  C["🤖 Customer AI client · Claude"] --> K["🔑 Customer API key"]
  I["👨‍💻 Internal AI client"] --> OAUTH["🔐 Microsoft Entra OAuth · approved group"]
  C --> DNS["🌐 Route 53 DNS"]
  I --> DNS
  DNS --> ALB["🔀 AWS Application Load Balancer · HTTPS"]
  ACM["🔒 AWS ACM TLS"] -. certificate .-> ALB
  WAF["🛡️ AWS WAF"] -. associated .-> ALB
  subgraph VPC["☁️ AWS VPC · private MCP service targets"]
    ALB -->|Customer path| EKS["☸️ Customer MCP · EKS service"]
    ALB -->|Internal path| EC2["🖥️ Internal MCP · EC2 / Docker Compose"]
    K -. validated by customer MCP .-> EKS
    OAUTH -. token validated by internal MCP .-> EC2
    EKS --> AUTH["🛡️ Read-only scope + tenant authorization"]
    EC2 --> AUTH
    AUTH --> API["🔌 Reference backend API"]
    AUTH --> DATA["🗄️ Local synthetic tenant data"]
    SM["🔑 Secrets Manager"] -. service credentials .-> EKS
    SM -. service credentials .-> EC2
  end
  DEV["🔀 Git repository"] --> CI["⚙️ Jenkins CI"] --> REG["📦 Amazon ECR"]
  CI --> GITOPS["🐙 Argo CD / approved Compose release"]
  GITOPS --> EKS
  GITOPS --> EC2
  REG -. immutable image .-> EKS
  REG -. immutable image .-> EC2
  ALB --> OBS["📈 CloudWatch / Datadog"]
  EKS --> OBS
  EC2 --> OBS
  classDef tested fill:#e6fbf3,stroke:#0a9f76,stroke-width:3px
  class AUTH,DATA tested
```

This code implements and tests the tool authorization component, not an MCP server, OAuth provider or actual network service. A trusted authentication layer must validate token signature, issuer, audience, expiry and entitlement before constructing a principal. Do not construct the principal from user-supplied tool arguments.

## Run
```sh
python3 -m unittest discover -s tests -v
```

The tests check tenant separation, denial of unknown tools and scopes, unauthenticated calls, argument smuggling and data mutation. A production service should also enforce rate limits, schema validation, access logs without secrets, network restrictions, secure service-to-service credentials, and explicit human approval for any future mutation tool. Deploy to staging first, verify authorization and health probes, then use controlled rollout and rollback.


[Technology icon sources and usage notes](../../ICON_SOURCES.md).
