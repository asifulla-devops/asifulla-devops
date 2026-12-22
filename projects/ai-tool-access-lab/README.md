# 🤖 Secure AI Tool Access Lab

A runnable educational example of the authorization boundary behind a read-only AI assistant or Model Context Protocol (MCP) service. Uses only original synthetic data.

## Reference architecture

![ai tool access lab architecture with visual symbols and implementation legend](architecture.svg)

### Flowchart

```mermaid
flowchart LR
  A["🤖 AI client"] --> B["🔑 HTTPS and authentication"]
  B --> C["🔌 MCP server"]
  C --> D["🛡️ Tool authorization and tenant boundary"]
  D --> E["🗄️ Read-only application API"]
  D --> F["📊 Audit events"]
```

This code implements and tests the tool authorization component, not an MCP server, OAuth provider or actual network service. A trusted authentication layer must validate token signature, issuer, audience, expiry and entitlement before constructing a principal. Do not construct the principal from user-supplied tool arguments.

## Run
```sh
python3 -m unittest discover -s tests -v
```

The tests check tenant separation, denial of unknown tools and scopes, unauthenticated calls, argument smuggling and data mutation. A production service should also enforce rate limits, schema validation, access logs without secrets, network restrictions, secure service-to-service credentials, and explicit human approval for any future mutation tool. Deploy to staging first, verify authorization and health probes, then use controlled rollout and rollback.
