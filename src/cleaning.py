"""Reusable cleaning functions for the PesaPap capstone.

Main entry point:  clean_all(users_raw, txns_raw) -> (users, txns, quarantine, log)

Principles: flag before you fill; never silently delete (rows that cannot be trusted
go to a quarantine table with a reason); log every rule with a count.
"""
import hashlib
import os
import numpy as np
import pandas as pd

OBS_END = pd.Timestamp("2026-11-30")
CHANNELS = {"agent referral": "Agent referral", "organic": "Organic",
            "social ads": "Social ads", "ussd promo": "USSD promo"}
COUNTY_FIX = {"nbi": "Nairobi"}
PRODUCTS = {"send money": "Send money", "airtime": "Airtime", "bill payment": "Bill payment",
            "merchant pay": "Merchant pay", "savings top-up": "Savings top-up"}
MAX_PLAUSIBLE_AMOUNT = 500_000   # KES per transaction; above this is treated as invalid
SALT = os.environ.get("PESAPAP_SALT", "demo-salt-change-me")


def pseudonymise(value, salt=SALT):
    """Salted SHA-256 of an identifier, shortened to 16 hex chars. One-way."""
    return hashlib.sha256(f"{salt}|{value}".encode()).hexdigest()[:16]


def _parse_dates(s):
    s = s.astype(str).str.strip().str.replace("/", "-", regex=False)
    return pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")


def clean_users(raw, log):
    u = raw.copy()
    log.append(("users", "Start", len(u), "raw rows"))
    # Uniqueness
    n = int(u["user_id"].duplicated().sum())
    u = u.drop_duplicates("user_id", keep="first").copy()
    log.append(("users", "Uniqueness", n, "repeated user_id rows removed (kept first)"))
    # Consistency
    raw_ch = u["acquisition_channel"].copy()
    u["acquisition_channel"] = u["acquisition_channel"].astype(str).str.strip().str.lower().map(CHANNELS)
    n_ch_fixed = int((raw_ch != u["acquisition_channel"]).sum())
    n_ch = int(u["acquisition_channel"].isna().sum())
    if n_ch:
        raise ValueError(f"{n_ch} unknown channel labels")
    c = u["county"].astype("string").str.strip()
    c = c.str.lower().replace(COUNTY_FIX).str.title()
    fixed = int((c.notna() & (c != raw.loc[u.index, "county"].astype("string"))).sum())
    u["county"] = c
    log.append(("users", "Consistency", n_ch_fixed + fixed,
                "channel labels (case/whitespace) and county spellings (case, 'Nbi', spaces) standardised"))
    # Completeness: flag, do not guess
    miss_c, miss_d = int(u["county"].isna().sum()), int(u["device_type"].isna().sum())
    u["county"] = u["county"].fillna("Unknown")
    u["device_type"] = u["device_type"].fillna("Unknown")
    log.append(("users", "Completeness", miss_c + miss_d,
                f"{miss_c} missing county and {miss_d} missing device_type labelled 'Unknown' (not imputed)"))
    # Validity: dates
    u["signup_date"] = _parse_dates(u["signup_date"])
    bad = u["signup_date"].isna() | (u["signup_date"] > OBS_END)
    quarantine = u.loc[bad, ["user_id"]].assign(source="users", reason="signup_date missing or in the future")
    u = u.loc[~bad].copy()
    log.append(("users", "Validity", int(bad.sum()),
                "users with future/unparseable signup_date moved to quarantine"))
    # Privacy
    u["user_hash"] = u["phone_number"].map(pseudonymise)
    u = u.drop(columns=["phone_number"])
    log.append(("users", "Privacy", len(u), "phone_number replaced by salted SHA-256 user_hash; raw number dropped"))
    log.append(("users", "End", len(u), "clean rows"))
    return u.reset_index(drop=True), quarantine


def clean_transactions(raw, users, log):
    t = raw.copy()
    log.append(("transactions", "Start", len(t), "raw rows"))
    n = int(t["txn_id"].duplicated().sum())
    t = t.drop_duplicates("txn_id", keep="first").copy()
    log.append(("transactions", "Uniqueness", n, "repeated txn_id rows removed (kept first)"))
    # Consistency
    raw_st, raw_pr = t["status"].copy(), t["product"].copy()
    t["status"] = t["status"].astype(str).str.strip().str.lower()
    t["product"] = t["product"].astype(str).str.strip().str.lower().map(PRODUCTS)
    n_cons = int((raw_st != t["status"]).sum() + (raw_pr != t["product"]).sum())
    assert t["status"].isin(["success", "failed"]).all() and t["product"].notna().all()
    log.append(("transactions", "Consistency", n_cons, "status and product labels standardised (case)"))
    # Validity: amount
    amt = t["amount"].astype(str).str.replace("KES", "", regex=False).str.replace(",", "", regex=False).str.strip()
    t["amount"] = pd.to_numeric(amt, errors="coerce")
    n_text = int(t["amount"].isna().sum())
    t["amount_missing"] = t["amount"].isna()
    invalid = t["amount"].notna() & ((t["amount"] <= 0) | (t["amount"] > MAX_PLAUSIBLE_AMOUNT))
    t["amount_invalid"] = invalid
    t.loc[invalid, "amount"] = np.nan
    log.append(("transactions", "Completeness", int(t["amount_missing"].sum()),
                "missing / 'N/A' amounts left NULL and flagged amount_missing (not imputed)"))
    log.append(("transactions", "Validity", int(invalid.sum()),
                f"negative or > KES {MAX_PLAUSIBLE_AMOUNT:,} amounts set NULL and flagged amount_invalid"))
    t["txn_date"] = _parse_dates(t["txn_date"])
    # Quarantine: cannot be attributed or are impossible
    q = []
    orphan = ~t["user_id"].isin(users["user_id"])
    q.append(t.loc[orphan, ["txn_id"]].assign(source="transactions", reason="user_id not in users (orphan)"))
    future = t["txn_date"].isna() | (t["txn_date"] > OBS_END)
    q.append(t.loc[future & ~orphan, ["txn_id"]].assign(source="transactions", reason="txn_date in the future or unparseable"))
    t = t.merge(users[["user_id", "signup_date"]], on="user_id", how="left")
    before = t["txn_date"] < t["signup_date"]
    q.append(t.loc[before & ~future & t["signup_date"].notna(), ["txn_id"]]
             .assign(source="transactions", reason="txn_date before signup_date"))
    quarantine = pd.concat(q, ignore_index=True)
    drop = t["txn_id"].isin(quarantine["txn_id"]) | t["signup_date"].isna()
    log.append(("transactions", "Accuracy", int(orphan.sum()), "orphan user_id rows moved to quarantine"))
    log.append(("transactions", "Timeliness", int((quarantine['reason'] != 'user_id not in users (orphan)').sum()),
                "future-dated and before-signup transactions moved to quarantine"))
    t = t.loc[~drop].drop(columns="signup_date").reset_index(drop=True)
    log.append(("transactions", "End", len(t), "clean rows"))
    return t, quarantine


def clean_all(users_raw, txns_raw):
    """Clean both tables. Returns (users, transactions, quarantine, log_df)."""
    log = []
    users, q_u = clean_users(users_raw, log)
    txns, q_t = clean_transactions(txns_raw, users, log)
    quarantine = pd.concat([q_u.rename(columns={"user_id": "record_id"}),
                            q_t.rename(columns={"txn_id": "record_id"})], ignore_index=True)
    log_df = pd.DataFrame(log, columns=["table", "step", "rows_affected", "description"])
    return users, txns, quarantine, log_df
