import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager

from financial_assistant.database import connect_database


@contextmanager
def client_database(client_id: int) -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    try:
        with connect_database() as source:
            if not source.execute(
                "SELECT 1 FROM clients WHERE client_id = ?", (client_id,)
            ).fetchone():
                raise ValueError("Client inconnu")
            for table, query in (
                ("portfolios", "SELECT * FROM portfolios WHERE client_id = ?"),
                (
                    "transactions",
                    """SELECT t.* FROM transactions t JOIN portfolios p
                    USING (portfolio_id) WHERE p.client_id = ?""",
                ),
                (
                    "positions",
                    """SELECT s.* FROM positions s JOIN portfolios p
                    USING (portfolio_id) WHERE p.client_id = ?""",
                ),
                ("assets", "SELECT * FROM assets WHERE ? IS NOT NULL"),
            ):
                cursor = source.execute(query, (client_id,))
                columns = ", ".join(f'"{column[0]}"' for column in cursor.description)
                placeholders = ", ".join("?" for _ in cursor.description)
                connection.execute(f"CREATE TABLE {table} ({columns})")
                connection.executemany(
                    f"INSERT INTO {table} VALUES ({placeholders})", cursor.fetchall()
                )
        connection.commit()
        connection.execute("PRAGMA query_only = ON")
        connection.set_authorizer(read_only_authorizer)
        yield connection
    finally:
        connection.close()


def read_only_authorizer(
    action: int,
    arg1: str | None,
    arg2: str | None,
    database: str | None,
    trigger: str | None,
) -> int:
    if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ):
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_FUNCTION and arg2 in {
        "sum",
        "avg",
        "count",
        "min",
        "max",
        "round",
        "coalesce",
        "strftime",
        "date",
        "abs",
    }:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY
