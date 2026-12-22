"""Tenant-isolated read-only AI tool authorization demonstration."""
from dataclasses import dataclass
from typing import FrozenSet

@dataclass(frozen=True)
class Principal:
    """Identity supplied by a trusted authentication layer, not tool arguments."""
    subject: str
    tenant: str
    scopes: FrozenSet[str]

DATA = {
    "org-a": {"service": "demo-a", "state": "healthy"},
    "org-b": {"service": "demo-b", "state": "degraded"},
}

TOOLS = {"get_service_status": "service:read"}

def visible_tools(principal):
    if not principal or not principal.subject or principal.tenant not in DATA:
        return []
    return sorted(tool for tool, scope in TOOLS.items() if scope in principal.scopes)

def call_tool(principal, name, arguments=None):
    if not principal or not principal.subject:
        raise PermissionError("authentication required")
    if name not in visible_tools(principal):
        raise PermissionError("access denied")
    # A caller cannot choose the tenant by supplying an argument.
    if arguments not in (None, {}):
        raise ValueError("unexpected arguments")
    return dict(DATA[principal.tenant])
