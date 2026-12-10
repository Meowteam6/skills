import pytest

from deploy.mcp.server import mcp


@pytest.mark.asyncio
async def test_mcp_exposes_deterministic_tools():
    names = {t.name for t in await mcp.list_tools()}
    assert {"create_tenant", "db_readonly_query", "rotate_secret"} <= names
