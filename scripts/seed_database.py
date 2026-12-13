import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = [
    (1, "AAPL", "Apple", 21000),
    (2, "MSFT", "Microsoft", 42000),
    (3, "AIR", "Airbus", 17500),
    (4, "SP500", "ETF S&P 500", 52000),
    (5, "WORLD", "ETF World", 11000),
]


def seed_database(path: Path, seed: int = 42) -> None:
    rng = random.Random(seed)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(path)
    connection = sqlite3.connect(path)
    try:
        with connection:
            connection.executescript((ROOT / "data/schema.sql").read_text())
            connection.executemany("INSERT INTO assets VALUES (?, ?, ?, ?)", ASSETS)
            for client_id in range(1, 101):
                connection.execute(
                    "INSERT INTO clients VALUES (?, ?, ?)",
                    (client_id, f"Client {client_id:03}", f"client{client_id}@example.test"),
                )
                for index, name in enumerate(("Principal", "Investissement")):
                    portfolio_id = 2 * client_id - 1 + index
                    connection.execute(
                        "INSERT INTO portfolios VALUES (?, ?, ?)",
                        (portfolio_id, client_id, name),
                    )
                    seed_portfolio(connection, portfolio_id, rng)
    finally:
        connection.close()


def seed_portfolio(
    connection: sqlite3.Connection, portfolio_id: int, rng: random.Random
) -> None:
    start = date(2026, 1, 1)
    cash = 2_000_000
    positions: dict[int, int] = {}
    insert_transaction(connection, portfolio_id, "deposit", cash, start)
    for index in range(1, 50):
        day = start + timedelta(days=index * 7 - 7)
        kind = rng.choice(("deposit", "withdrawal", "buy"))
        asset_id = None
        quantity = None
        amount = rng.randint(10, 100) * 1000
        if kind == "buy":
            asset_id, _, _, price = rng.choice(ASSETS)
            quantity = rng.randint(1, 3)
            amount = quantity * price
        if kind != "deposit" and amount > cash:
            kind, asset_id, quantity = "deposit", None, None
        cash += amount if kind == "deposit" else -amount
        insert_transaction(connection, portfolio_id, kind, amount, day, asset_id, quantity)
        if asset_id is not None and quantity is not None:
            positions[asset_id] = positions.get(asset_id, 0) + quantity
    connection.executemany(
        "INSERT INTO positions VALUES (?, ?, ?)",
        [(portfolio_id, asset_id, quantity) for asset_id, quantity in positions.items()],
    )


def insert_transaction(
    connection: sqlite3.Connection,
    portfolio_id: int,
    kind: str,
    amount: int,
    day: date,
    asset_id: int | None = None,
    quantity: int | None = None,
) -> None:
    connection.execute(
        """INSERT INTO transactions
        (portfolio_id, kind, amount_cents, transaction_date, asset_id, quantity)
        VALUES (?, ?, ?, ?, ?, ?)""",
        (portfolio_id, kind, amount, day.isoformat(), asset_id, quantity),
    )


if __name__ == "__main__":
    seed_database(ROOT / "data/finance.db")
