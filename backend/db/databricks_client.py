import os
import logging
from contextlib import contextmanager
from databricks import sql

logger = logging.getLogger(__name__)


@contextmanager
def get_connection():
    """Open a Databricks SQL connection and ensure it is closed after use."""
    host = os.environ["DATABRICKS_HOST"]
    http_path = os.environ["DATABRICKS_HTTP_PATH"]
    token = os.environ["DATABRICKS_TOKEN"]

    conn = sql.connect(
        server_hostname=host,
        http_path=http_path,
        access_token=token,
    )
    try:
        yield conn
    finally:
        conn.close()


def execute_query(query: str, params: dict | None = None) -> list[dict]:
    """
    Execute a SQL query against Databricks and return rows as a list of dicts.

    Parameters are passed as named placeholders (:param_name) to prevent
    SQL injection. Never interpolate user input directly into query strings.
    """
    params = params or {}
    logger.info("Executing Databricks query: %s | params: %s", query[:120], list(params.keys()))

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, params)
            if cursor.description is None:
                return []
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            return [dict(zip(columns, row)) for row in rows]


def execute_scalar(query: str, params: dict | None = None):
    """Execute a query and return the first column of the first row."""
    rows = execute_query(query, params)
    if rows:
        return list(rows[0].values())[0]
    return None
