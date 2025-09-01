from __future__ import annotations

import mysql.connector
from mysql.connector.connection import MySQLConnection
from typing import Iterable, List, Tuple, Optional

from .config import MySQLConfig


def create_connection(cfg: MySQLConfig) -> MySQLConnection:
    connection = mysql.connector.connect(
        host=cfg.host,
        port=cfg.port,
        user=cfg.user,
        password=cfg.password,
        database=cfg.database,
        ssl_disabled=cfg.ssl_disabled,
        autocommit=True,  # 연결 시점에 autocommit 강제 설정
    )
    return connection


def query_all(connection: MySQLConnection, sql: str, params: Optional[Iterable] = None) -> Tuple[List[str], List[Tuple]]:
    cursor = connection.cursor()
    try:
        cursor.execute(sql, params or ())
        rows = cursor.fetchall()
        column_names = [desc[0] for desc in cursor.description] if cursor.description else []
        return column_names, rows
    finally:
        cursor.close()


def execute_dml(connection: MySQLConnection, sql: str, params: Optional[Iterable] = None) -> Tuple[int, Optional[int]]:
    """Execute INSERT/UPDATE/DELETE and return affected rows and lastrowid if available.

    The caller is responsible for committing or rolling back the transaction.
    """
    cursor = connection.cursor()
    try:
        cursor.execute(sql, params or ())
        affected = cursor.rowcount
        last_id = getattr(cursor, "lastrowid", None)
        return affected, last_id
    finally:
        cursor.close()


