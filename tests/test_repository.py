import sqlite3

import pytest

from src.financial_assistant.database import connect_database
from src.financial_assistant.repository import PortfolioRepository
from src.financial_assistant.tools import PortfolioTools


def test_seed_counts():
    with connect_database() as connection:
        for table, count in (("clients", 100), ("portfolios", 200), ("transactions", 10000)):
            assert connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == count
        assert not connection.execute("PRAGMA foreign_key_check").fetchall()


def test_read_only():
    with connect_database() as connection, pytest.raises(sqlite3.OperationalError):
        connection.execute("DELETE FROM clients")


def test_client_isolation():
    with connect_database() as connection:
        for client_id in (1, 2, 100):
            repo = PortfolioRepository(connection, client_id)
            expected = connection.execute(
                """SELECT SUM(CASE WHEN kind = 'deposit' THEN amount_cents ELSE -amount_cents END)
                FROM transactions WHERE portfolio_id IN (?, ?)""",
                (2 * client_id - 1, 2 * client_id),
            ).fetchone()[0]
            assert sum(row["balance_cents"] for row in repo.get_balance()) == expected
            assert len(repo.get_transactions(100)) == 100


def test_invalid_client():
    with connect_database() as connection, pytest.raises(ValueError):
        PortfolioRepository(connection, 999)


@pytest.mark.parametrize("limit", [0, -1, 101])
def test_invalid_limit(limit):
    with pytest.raises(ValueError):
        PortfolioTools(1).get_transactions(limit)


def test_flows_and_balance():
    tools = PortfolioTools(1)
    flows = tools.get_cash_flows("2026-01-01", "2026-12-31")
    assert tools.get_balance()["total_cents"] == (
        flows["deposit"] - flows["withdrawal"] - flows["buy"]
    )
    assert tools.get_cash_flows("2025-01-01", "2025-12-31") == dict.fromkeys(flows, 0)


def test_invalid_dates():
    with pytest.raises(ValueError):
        PortfolioTools(1).get_cash_flows("2026-02-01", "2026-01-01")


def test_positions_match_purchases():
    with connect_database() as connection:
        rows = connection.execute(
            """SELECT portfolio_id, asset_id, SUM(quantity) FROM transactions
            WHERE kind = 'buy' GROUP BY portfolio_id, asset_id
            EXCEPT SELECT portfolio_id, asset_id, quantity FROM positions"""
        ).fetchall()
        assert not rows


def test_value():
    tools = PortfolioTools(1)
    value = tools.get_portfolio_value()
    assert value["total_cents"] == value["cash_cents"] + value["assets_cents"]
    assert value["assets_cents"] > 0


def test_largest_transaction():
    transaction = PortfolioTools(1).get_largest_transaction()
    assert transaction is not None
    assert transaction["amount_cents"] == 2_000_000
