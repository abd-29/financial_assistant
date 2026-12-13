from datetime import date
from typing import Any

from financial_assistant.database import connect_database
from financial_assistant.repository import PortfolioRepository


class PortfolioTools:
    def __init__(self, client_id: int):
        self.client_id = client_id

    def get_balance(self) -> dict[str, Any]:
        """Retourne les soldes en espèces et leur somme, en centimes EUR."""
        with connect_database() as connection:
            balances = PortfolioRepository(connection, self.client_id).get_balance()
        return {"portfolios": balances, "total_cents": sum(r["balance_cents"] for r in balances)}

    def get_transactions(self, limit: int = 5) -> list[dict[str, Any]]:
        """Retourne les dernières transactions (limit entre 1 et 100)."""
        with connect_database() as connection:
            return PortfolioRepository(connection, self.client_id).get_transactions(limit)

    def get_cash_flows(self, start_date: str, end_date: str) -> dict[str, int]:
        """Retourne dépôts, retraits et achats en centimes EUR, dates ISO inclusives."""
        start, end = date.fromisoformat(start_date), date.fromisoformat(end_date)
        if start > end:
            raise ValueError("Dates inversées")
        with connect_database() as connection:
            rows = PortfolioRepository(connection, self.client_id).get_cash_flows(
                start.isoformat(), end.isoformat()
            )
        totals = dict.fromkeys(("deposit", "withdrawal", "buy"), 0)
        totals.update({row["kind"]: row["total_cents"] for row in rows})
        return totals

    def get_positions(self) -> list[dict[str, Any]]:
        """Retourne les actifs détenus, quantités et valeurs en centimes EUR."""
        with connect_database() as connection:
            return PortfolioRepository(connection, self.client_id).get_positions()

    def get_portfolio_value(self) -> dict[str, int]:
        """Retourne la valorisation totale, espèces incluses, en centimes EUR."""
        cash = self.get_balance()["total_cents"]
        assets = sum(row["value_cents"] for row in self.get_positions())
        return {"cash_cents": cash, "assets_cents": assets, "total_cents": cash + assets}

    def get_largest_transaction(self) -> dict[str, Any] | None:
        """Retourne la transaction du montant le plus élevé, dépôts inclus."""
        with connect_database() as connection:
            return PortfolioRepository(connection, self.client_id).get_largest_transaction()
