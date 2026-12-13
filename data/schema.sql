PRAGMA foreign_keys = ON;
CREATE TABLE clients (
    client_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);
CREATE TABLE portfolios (
    portfolio_id INTEGER PRIMARY KEY,
    client_id INTEGER NOT NULL REFERENCES clients(client_id),
    name TEXT NOT NULL
);
CREATE TABLE assets (
    asset_id INTEGER PRIMARY KEY,
    symbol TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    price_cents INTEGER NOT NULL CHECK (price_cents >= 0)
);
CREATE TABLE transactions (
    transaction_id INTEGER PRIMARY KEY,
    portfolio_id INTEGER NOT NULL REFERENCES portfolios(portfolio_id),
    kind TEXT NOT NULL CHECK (kind IN ('deposit','withdrawal','buy')),
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    transaction_date TEXT NOT NULL,
    asset_id INTEGER REFERENCES assets(asset_id),
    quantity INTEGER,
    CHECK ((kind = 'buy' AND asset_id IS NOT NULL AND quantity > 0)
        OR (kind != 'buy' AND asset_id IS NULL AND quantity IS NULL))
);
CREATE TABLE positions (
    portfolio_id INTEGER NOT NULL REFERENCES portfolios(portfolio_id),
    asset_id INTEGER NOT NULL REFERENCES assets(asset_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (portfolio_id, asset_id)
);
CREATE INDEX idx_portfolios_client ON portfolios(client_id);
CREATE INDEX idx_transactions_portfolio_date ON transactions(portfolio_id, transaction_date);
