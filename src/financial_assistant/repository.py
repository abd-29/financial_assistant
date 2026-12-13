import sqlite3
from typing import Any


class PortfolioRepository:
    def __init__(self, connection: sqlite3.Connection, client_id: int):
        self.connection = connection
        self.client_id = client_id
        if not connection.execute(
            "SELECT 1 FROM clients WHERE client_id = ?", (client_id,)
        ).fetchone():
            raise ValueError("Client inconnu")

    def get_balance(self) -> list[dict[str, Any]]:
        return self._fetch(
            """SELECT p.name AS portfolio,
                COALESCE(SUM(CASE WHEN t.kind = 'deposit' THEN t.amount_cents
                    ELSE -t.amount_cents END), 0) AS balance_cents
            FROM portfolios p LEFT JOIN transactions t USING (portfolio_id)
            WHERE p.client_id = ? GROUP BY p.portfolio_id ORDER BY p.portfolio_id"""
        )

    def get_transactions(self, limit: int = 5) -> list[dict[str, Any]]:
        if not 1 <= limit <= 100:
            raise ValueError("La limite doit être comprise entre 1 et 100")
        return self._fetch(
            """SELECT p.name AS portfolio, t.kind, t.amount_cents, t.transaction_date
            FROM transactions t JOIN portfolios p USING (portfolio_id)
            WHERE p.client_id = ?
            ORDER BY t.transaction_date DESC, t.transaction_id DESC LIMIT ?""",
            (limit,),
        )

    def get_cash_flows(self, start_date: str, end_date: str) -> list[dict[str, Any]]:
        return self._fetch(
            """SELECT t.kind, SUM(t.amount_cents) AS total_cents
            FROM transactions t JOIN portfolios p USING (portfolio_id)
            WHERE p.client_id = ? AND t.transaction_date BETWEEN ? AND ?
            GROUP BY t.kind ORDER BY t.kind""",
            (start_date, end_date),
        )

    def get_positions(self) -> list[dict[str, Any]]:
        return self._fetch(
            """SELECT p.name AS portfolio, a.symbol, a.name, s.quantity,
                a.price_cents, s.quantity * a.price_cents AS value_cents
            FROM positions s JOIN portfolios p USING (portfolio_id)
            JOIN assets a USING (asset_id) WHERE p.client_id = ?
            ORDER BY p.portfolio_id, a.symbol"""
        )

    def get_largest_transaction(self) -> dict[str, Any] | None:
        rows = self._fetch(
            """SELECT p.name AS portfolio, t.kind, t.amount_cents, t.transaction_date
            FROM transactions t JOIN portfolios p USING (portfolio_id)
            WHERE p.client_id = ? ORDER BY t.amount_cents DESC, t.transaction_id LIMIT 1"""
        )
        return rows[0] if rows else None

    def _fetch(self, sql: str, parameters: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
        rows = self.connection.execute(sql, (self.client_id, *parameters)).fetchall()
        return [dict(row) for row in rows]
