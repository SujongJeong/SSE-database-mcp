from __future__ import annotations

import os
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from .config import load_server_config, load_mysql_config
from .tools import register_tools


def run() -> None:
    load_dotenv()

    server_cfg = load_server_config()
    mysql_cfg = load_mysql_config()

    app = FastMCP("mysql-mcp-sse", host=server_cfg.host, port=server_cfg.port)
    register_tools(app, mysql_cfg)

    # SSE transport
    app.run(transport="sse")


if __name__ == "__main__":
    run()


