import sqlite3

import pytest

from src.financial_assistant.sandbox import client_database


def test_client_database():
    with client_database(2) as connection:
        assert connection.execute("SELECT DISTINCT client_id FROM portfolios").fetchone()[0] == 2
        assert connection.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 100
        assert connection.execute("SELECT MIN(portfolio_id) FROM transactions").fetchone()[0] == 3


@pytest.mark.parametrize(
    "sql", ["DELETE FROM portfolios", "ATTACH DATABASE 'x' AS x", "PRAGMA query_only=OFF"]
)
def test_forbidden_queries(sql):
    with client_database(1) as connection, pytest.raises(sqlite3.DatabaseError):
        connection.execute(sql)
