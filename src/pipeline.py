"""Build the analysis database: raw CSV -> clean -> SQLite (data/pesapap.db).

ensure_database() is called at the top of notebooks 02 and 03, so each notebook
can be run on its own after `pip install -r requirements.txt`.
"""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "data"))
from src.cleaning import clean_all  # noqa: E402

RAW = ROOT / "data" / "raw"
DB = ROOT / "data" / "pesapap.db"

SCHEMA = """
PRAGMA foreign_keys = ON;
DROP TABLE IF EXISTS transactions; DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS counties; DROP TABLE IF EXISTS quarantine; DROP TABLE IF EXISTS cleaning_log;
CREATE TABLE counties (county TEXT PRIMARY KEY, region TEXT NOT NULL);
CREATE TABLE users (
    user_id TEXT PRIMARY KEY, signup_date TEXT NOT NULL,
    county TEXT NOT NULL, acquisition_channel TEXT NOT NULL,
    device_type TEXT NOT NULL, user_hash TEXT NOT NULL UNIQUE);
CREATE TABLE transactions (
    txn_id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL REFERENCES users(user_id),
    txn_date TEXT NOT NULL, product TEXT NOT NULL, amount REAL,
    status TEXT NOT NULL CHECK (status IN ('success','failed')),
    amount_missing INTEGER NOT NULL, amount_invalid INTEGER NOT NULL);
CREATE TABLE quarantine (record_id TEXT, source TEXT, reason TEXT);
CREATE TABLE cleaning_log (tbl TEXT, step TEXT, rows_affected INTEGER, description TEXT);
CREATE INDEX idx_txn_user ON transactions(user_id);
CREATE INDEX idx_txn_date ON transactions(txn_date);
"""


def load_raw():
    if not (RAW / "users_raw.csv").exists():
        import generate_data
        generate_data.main(str(RAW))
    return (pd.read_csv(RAW / "users_raw.csv"), pd.read_csv(RAW / "transactions_raw.csv"),
            pd.read_csv(RAW / "counties.csv"))


def build_database(db_path=DB):
    users_raw, txns_raw, counties = load_raw()
    users, txns, quarantine, log = clean_all(users_raw, txns_raw)
    for df, col in ((users, "signup_date"), (txns, "txn_date")):
        df[col] = df[col].dt.strftime("%Y-%m-%d")
    txns["amount_missing"] = txns["amount_missing"].astype(int)
    txns["amount_invalid"] = txns["amount_invalid"].astype(int)
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)
    counties.to_sql("counties", conn, if_exists="append", index=False)
    users.to_sql("users", conn, if_exists="append", index=False)
    txns.to_sql("transactions", conn, if_exists="append", index=False)
    quarantine.to_sql("quarantine", conn, if_exists="append", index=False)
    log.rename(columns={"table": "tbl"}).to_sql("cleaning_log", conn, if_exists="append", index=False)
    conn.commit()
    conn.close()
    return db_path


def ensure_database():
    if not DB.exists():
        build_database()
    return sqlite3.connect(DB)


if __name__ == "__main__":
    print("Built", build_database())
