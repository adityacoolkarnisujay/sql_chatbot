import sqlite3
import os
from dotenv import load_dotenv

load_dotenv()
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.getenv('DB_PATH', 'enterprise.db'))

BLOCKED = ['DROP TABLE', 'DROP DATABASE', 'TRUNCATE', 'ALTER TABLE', 'CREATE TABLE', 'ATTACH', 'DETACH']
INTERNAL_TABLES = {'sqlite_sequence', 'sqlite_stat1', 'sqlite_master'}


def get_schema():
    """Return DB schema as a dict: {table: [{name, type, pk}]}"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [r[0] for r in c.fetchall() if r[0] not in INTERNAL_TABLES]
    schema = {}
    for tbl in tables:
        c.execute(f"PRAGMA table_info({tbl})")
        schema[tbl] = [{"name": col[1], "type": col[2], "pk": bool(col[5])} for col in c.fetchall()]
    conn.close()
    return schema


def get_schema_text():
    """Return a rich, explicit schema description for the LLM prompt."""
    schema = get_schema()
    lines = []
    for tbl, cols in schema.items():
        lines.append(f"\nTABLE: {tbl}")
        lines.append("  Columns:")
        for c in cols:
            pk_marker = " [PRIMARY KEY]" if c['pk'] else ""
            lines.append(f"    - {tbl}.{c['name']} ({c['type'] or 'TEXT'}){pk_marker}")
    return "\n".join(lines)


def execute_query(sql: str) -> dict:
    """Execute any SQL and return structured results."""
    sql_clean = sql.strip().rstrip(';').strip()
    sql_upper = sql_clean.upper()

    for kw in BLOCKED:
        if kw in sql_upper:
            return {"error": f"Operation '{kw}' is not permitted.", "columns": [], "rows": [], "row_count": 0, "rows_affected": 0}

    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute(sql_clean)

        if sql_upper.lstrip().startswith(('SELECT', 'WITH', 'PRAGMA')):
            rows = c.fetchall()
            columns = [d[0] for d in c.description] if c.description else []
            result = {
                "columns": columns,
                "rows": [list(r) for r in rows],
                "row_count": len(rows),
                "rows_affected": 0,
                "error": None
            }
        else:
            conn.commit()
            result = {
                "columns": [],
                "rows": [],
                "row_count": 0,
                "rows_affected": c.rowcount,
                "error": None
            }

        conn.close()
        return result

    except sqlite3.Error as e:
        return {"error": f"SQL Error: {str(e)}", "columns": [], "rows": [], "row_count": 0, "rows_affected": 0}
    except Exception as e:
        return {"error": f"Execution error: {str(e)}", "columns": [], "rows": [], "row_count": 0, "rows_affected": 0}
