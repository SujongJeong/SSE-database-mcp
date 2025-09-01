from __future__ import annotations
from typing import Dict, Any
from mcp.server.fastmcp import FastMCP
from .config import MySQLConfig
from .db import create_connection


def _convert_show_to_select(sql: str, database: str) -> str:
    """SHOW 명령어를 information_schema 쿼리로 변환"""
    sql_lower = sql.strip().lower()
    
    if "show tables" in sql_lower:
        return f"SELECT table_name FROM information_schema.tables WHERE table_schema = '{database}' AND table_type = 'BASE TABLE'"
    elif "show databases" in sql_lower:
        return "SELECT schema_name FROM information_schema.schemata"
    elif "show columns" in sql_lower or "show fields" in sql_lower:
        # SHOW COLUMNS FROM table_name 형식 파싱
        parts = sql.strip().split()
        if len(parts) >= 4 and parts[2].lower() == "from":
            table_name = parts[3].strip("`'\"")
            return f"SELECT column_name, data_type, is_nullable, column_key, column_default, extra FROM information_schema.columns WHERE table_schema = '{database}' AND table_name = '{table_name}' ORDER BY ordinal_position"
    
    return sql  # 변환할 수 없는 경우 원본 반환


def register_tools(app: FastMCP, cfg: MySQLConfig) -> None:
    @app.tool()
    def execute_query(sql: str) -> Dict[str, Any]:
        """Execute any SQL query (SELECT, INSERT, UPDATE, DELETE, CREATE, DROP, etc.)
        
        Returns:
            - SELECT: {columns: [...], rows: [[...], ...]}
            - DML/DDL: {affected_rows: n, last_insert_id?: id}
        """
        if not sql.strip():
            raise ValueError("Empty SQL query")
        
        conn = None
        cursor = None
        try:
            conn = create_connection(cfg)
            cursor = conn.cursor()
            
            original_sql = sql
            
            # SHOW 명령어를 information_schema 쿼리로 변환
            if sql.strip().lower().startswith('show'):
                sql = _convert_show_to_select(sql, cfg.database)
            
            # 쿼리 실행
            cursor.execute(sql)
            
            # 쿼리 종류에 따라 결과 처리
            sql_type = original_sql.strip().lower().split()[0]
            
            if sql_type in ('insert', 'update', 'delete'):
                affected = cursor.rowcount
                last_id = getattr(cursor, "lastrowid", None)
                
                # 변경사항 커밋
                conn.commit()
                
                result = {"affected_rows": affected}
                if sql_type == 'insert' and last_id is not None:
                    result["last_insert_id"] = last_id
                return result
                
            elif sql_type == 'select' or original_sql.strip().lower().startswith('show'):
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
                rows = cursor.fetchall()
                
                # SHOW 명령어 변환 시 원래 컬럼명으로 매핑
                if original_sql.strip().lower().startswith('show'):
                    if "tables" in original_sql.lower():
                        columns = [f"Tables_in_{cfg.database}"]
                    elif "databases" in original_sql.lower():
                        columns = ["Database"]
                    elif "columns" in original_sql.lower() or "fields" in original_sql.lower():
                        columns = ["Field", "Type", "Null", "Key", "Default", "Extra"]
                
                return {"columns": columns, "rows": [list(r) for r in rows]}
                
            else:  # CREATE, DROP, ALTER 등 기타 DDL
                conn.commit()
                return {"affected_rows": cursor.rowcount, "message": "DDL query executed successfully."}
                
        except Exception as e:
            if conn:
                try: conn.rollback()
                except: pass
            return {"error": str(e), "error_type": type(e).__name__}
        finally:
            if cursor:
                try: cursor.close()
                except: pass
            if conn:
                try: conn.close()
                except: pass