"""Stage 2: the same deterministic tools, exposed over MCP (Python SDK v2: MCPServer).
Registered in .mcp.json; tools appear to Claude Code as mcp__deploy-tools__<name>."""
import os

from mcp.server.mcpserver import MCPServer

from deploy.tools import sensitive

mcp = MCPServer("deploy-tools")
ENV = os.environ.get("DEPLOY_ENV", "local")
ACTOR = os.environ.get("DEPLOY_ACTOR", "agent:deploy")


@mcp.tool()
def create_tenant(customer: str, region: str) -> dict:
    """Create (or return the existing) tenant for a customer in this server's environment."""
    return sensitive.create_tenant(customer, region, ENV, ACTOR)


@mcp.tool()
def db_readonly_query(view: str, customer: str) -> list[dict]:
    """Read an allowlisted, PHI-free view (tenant_summary, sync_counts, sso_status). Output is redacted."""
    return sensitive.db_readonly_query(view, customer, ENV, ACTOR)


@mcp.tool()
def rotate_secret(secret_ref: str) -> dict:
    """Rotate a vault:// secret in local/staging. Prod rotation needs a human approval via the workflow."""
    return sensitive.rotate_secret(secret_ref, ENV, ACTOR)


if __name__ == "__main__":
    mcp.run()  # stdio
