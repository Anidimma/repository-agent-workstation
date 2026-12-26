"""Check the workstation's status-only build against the installed Resolve script."""
import asyncio
import json
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def probe():
    root = Path(__file__).resolve().parents[1]
    server = root / "davinci-resolve-lua-mcp/server/status/index.js"
    state = Path(os.environ["USERPROFILE"]) / ".davinci-resolve-lua-mcp/cursebreaker-status"
    params = StdioServerParameters(
        command=str(Path(os.environ["ProgramFiles"]) / "nodejs/node.exe"),
        args=[str(server)], cwd=str(server.parent),
        env={"RLB_AUTO_INSTALL": "false", "RLB_STATE_DIR": state.as_posix()},
    )
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            names = [item.name for item in (await session.list_tools()).tools]
            if names != ["resolve_status"]:
                raise RuntimeError("Unexpected MCP tool list")
            result = await session.call_tool("resolve_status", {})
            if result.isError:
                raise RuntimeError(str(result.content)[:300])
            status = result.structuredContent or json.loads(result.content[0].text)
            print(json.dumps({k: status.get(k) for k in (
                "alive", "reason", "start_instruction", "ping", "config_problems"
            )}, indent=2))
            return status["alive"]


if __name__ == "__main__":
    raise SystemExit(0 if asyncio.run(asyncio.wait_for(probe(), 25)) else 2)
