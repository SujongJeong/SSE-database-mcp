from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class ServerConfig:
    host: str
    port: int


@dataclass(frozen=True)
class MySQLConfig:
    host: str
    port: int
    user: str
    password: str
    database: str
    ssl_disabled: bool


def _get_env(name: str, default: str | None = None) -> str:
    value = os.environ.get(name, default)
    if value is None:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def load_server_config() -> ServerConfig:
    host = os.environ.get("MCP_HOST", "127.0.0.1")
    port = int(os.environ.get("MCP_PORT", "7999"))
    return ServerConfig(host=host, port=port)


def load_mysql_config() -> MySQLConfig:
    host = _get_env("MYSQL_HOST", "127.0.0.1")
    port = int(os.environ.get("MYSQL_PORT", "3306"))
    user = _get_env("MYSQL_USER", "root")
    password = _get_env("MYSQL_PASSWORD", "pass")
    database = _get_env("MYSQL_DATABASE", "testdb")
    ssl_disabled = os.environ.get("MYSQL_SSL_DISABLED", "true").lower() in {"1", "true", "yes"}
    return MySQLConfig(
        host=host,
        port=port,
        user=user,
        password=password,
        database=database,
        ssl_disabled=ssl_disabled,
    )
