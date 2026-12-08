"""PesaPap capstone data generator (synthetic, seeded, reproducible).

Run:  python data/generate_data.py
Creates in data/raw/: users_raw.csv, transactions_raw.csv, counties.csv
The clean 'world' is generated first, then realistic data-quality problems are
injected so the cleaning audit has real findings.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 2026
N_USERS = 6000
SIGNUP_START = "2026-01-01"
SIGNUP_DAYS = 243            # 1 Jan .. 31 Aug 2026
OBS_END = "2026-11-30"

COUNTIES = {  # county: (region, share of users, failure uplift)
    "Nairobi": ("Central", 0.30, 0.00), "Mombasa": ("Coast", 0.12, 0.00),
    "Kisumu": ("Western", 0.10, 0.01), "Nakuru": ("Rift Valley", 0.12, 0.01),
    "Eldoret": ("Rift Valley", 0.08, 0.01), "Kiambu": ("Central", 0.10, 0.00),
    "Machakos": ("Eastern", 0.08, 0.01), "Turkana": ("Rift Valley", 0.10, 0.09),
}
CHANNELS = {  # channel: (share, mean active days, txns per active day, amount median)
    "Agent referral": (0.30, 150, 0.11, 1500),
    "Organic": (0.25, 110, 0.10, 1300),
    "Social ads": (0.30, 55, 0.09, 900),
    "USSD promo": (0.15, 90, 0.12, 600),
}
PRODUCTS = {"Send money": (0.38, 1.0), "Airtime": (0.22, 0.12), "Bill payment": (0.20, 1.6),
            "Merchant pay": (0.14, 0.8), "Savings top-up": (0.06, 1.3)}
DEVICES = {"Smartphone": 0.68, "Feature phone": 0.32}


def build_clean_world(rng):
    start = pd.Timestamp(SIGNUP_START)
    end = pd.Timestamp(OBS_END)
    ch_names = list(CHANNELS)
    co_names = list(COUNTIES)
    users = pd.DataFrame({
        "user_id": [f"U{i:05d}" for i in range(1, N_USERS + 1)],
        "signup_date": start + pd.to_timedelta(rng.integers(0, SIGNUP_DAYS, N_USERS), unit="D"),
        "county": rng.choice(co_names, N_USERS, p=[COUNTIES[c][1] for c in co_names]),
        "acquisition_channel": rng.choice(ch_names, N_USERS, p=[CHANNELS[c][0] for c in ch_names]),
        "device_type": rng.choice(list(DEVICES), N_USERS, p=list(DEVICES.values())),
    })
    users["phone_number"] = ["07" + str(x).zfill(8) for x in rng.choice(10**8, N_USERS, replace=False)]
    p_names = list(PRODUCTS)
    p_probs = [PRODUCTS[p][0] for p in p_names]
    rows = []
    for u in users.itertuples(index=False):
        ch_share, mean_life, rate, med = CHANNELS[u.acquisition_channel]
        fail_p = 0.04 + COUNTIES[u.county][2] + (0.06 if u.device_type == "Feature phone" else 0.0)
        # first 14 days: draw early txns to see if user hits a failure, which raises churn
        life = rng.exponential(mean_life)
        n_early = rng.poisson(rate * min(14, life) * 1.4 + 0.3)
        # Planted effect: a failed transaction in the first 14 days cuts the user's
        # active lifetime (independent of how many early transactions they make).
        early_fail = rng.random() < 1 - (1 - fail_p) ** 3
        if early_fail:
            life = life * 0.55
        life = max(life, 1.0)
        days_avail = (end - u.signup_date).days
        n = max(rng.poisson(rate * min(life, days_avail) + 1.0), 1 if early_fail else 0)
        offs = np.where(np.arange(n) < n_early, rng.integers(0, 14, n),
                        rng.uniform(0, min(life, days_avail), n)).astype(int)
        offs = np.clip(offs, 0, days_avail)
        for idx, off in enumerate(offs):
            prod = rng.choice(p_names, p=p_probs)
            amt = rng.lognormal(np.log(med * PRODUCTS[prod][1]), 0.7)
            forced = early_fail and idx == 0
            if forced:
                off = min(int(off), 13)
            status = "failed" if (forced or rng.random() < fail_p) else "success"
            rows.append((u.user_id, u.signup_date + pd.Timedelta(days=int(off)), prod,
                         round(float(amt), 0), status))
    txns = pd.DataFrame(rows, columns=["user_id", "txn_date", "product", "amount", "status"])
    txns = txns.sort_values(["txn_date", "user_id"]).reset_index(drop=True)
    txns.insert(0, "txn_id", [f"T{i:07d}" for i in range(1, len(txns) + 1)])
    counties = pd.DataFrame([(c, v[0]) for c, v in COUNTIES.items()], columns=["county", "region"])
    return users, txns, counties


def inject_problems(users, txns, counties, rng):
    u = users.copy()
    t = txns.copy()
    u["signup_date"] = u["signup_date"].dt.strftime("%Y-%m-%d")
    t["txn_date"] = t["txn_date"].dt.strftime("%Y-%m-%d")
    t["amount"] = t["amount"].astype(object)
    # USERS --------------------------------------------------------------
    i = rng.choice(len(u), 240, replace=False)                      # Consistency: spelling/case
    u.loc[i[:120], "acquisition_channel"] = u.loc[i[:120], "acquisition_channel"].str.upper()
    u.loc[i[120:], "acquisition_channel"] = u.loc[i[120:], "acquisition_channel"].str.lower() + " "
    j = rng.choice(len(u), 150, replace=False)
    u.loc[j[:75], "county"] = u.loc[j[:75], "county"].str.lower()
    u.loc[j[75:], "county"] = u.loc[j[75:], "county"].replace({"Nairobi": "Nbi", "Mombasa": "Mombasa "})
    k = rng.choice(len(u), 300, replace=False)                      # Completeness
    u.loc[k[:180], "device_type"] = np.nan
    u.loc[k[180:], "county"] = np.nan
    d = rng.choice(len(u), 40, replace=False)                       # Uniqueness: repeated user rows
    u = pd.concat([u, u.iloc[d]], ignore_index=True)
    f = rng.choice(len(u), 25, replace=False)                       # Validity: bad signup dates
    u.loc[f[:15], "signup_date"] = "2027-03-15"
    u.loc[f[15:], "signup_date"] = u.loc[f[15:], "signup_date"].str.replace("-", "/")
    # TRANSACTIONS -------------------------------------------------------
    m = rng.choice(len(t), 400, replace=False)                      # Completeness: amount
    t.loc[m[:300], "amount"] = np.nan
    t.loc[m[300:], "amount"] = "N/A"
    n_ = rng.choice(len(t), 60, replace=False)                      # Validity: negative / absurd
    t.loc[n_[:30], "amount"] = -abs(t.loc[n_[:30], "amount"].astype(float).fillna(500))
    t.loc[n_[30:], "amount"] = 9_999_999
    s = rng.choice(len(t), 500, replace=False)                      # Consistency
    t.loc[s[:250], "status"] = t.loc[s[:250], "status"].str.upper()
    t.loc[s[250:], "product"] = t.loc[s[250:], "product"].str.lower()
    c = rng.choice(len(t), 300, replace=False)                      # Consistency: amount as text
    t.loc[c, "amount"] = t.loc[c, "amount"].map(lambda x: f"KES {x:,.0f}" if isinstance(x, float) and x == x else x)
    b = rng.choice(len(t), 350, replace=False)                      # Timeliness: before signup
    t.loc[b, "txn_date"] = (pd.to_datetime(t.loc[b, "txn_date"]) - pd.to_timedelta(rng.integers(5, 40, 350), unit="D")).dt.strftime("%Y-%m-%d")
    fu = rng.choice(len(t), 20, replace=False)                      # Timeliness: future dated
    t.loc[fu, "txn_date"] = "2027-02-01"
    dd = rng.choice(len(t), 700, replace=False)                     # Uniqueness
    t = pd.concat([t, t.iloc[dd]], ignore_index=True)
    o = rng.choice(len(t), 60, replace=False)                       # Accuracy: orphan user ids
    t.loc[o, "user_id"] = "U99999"
    return u, t, counties


def main(out_dir="data/raw"):
    rng = np.random.default_rng(SEED)
    users, txns, counties = build_clean_world(rng)
    u, t, c = inject_problems(users, txns, counties, rng)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    u.to_csv(out / "users_raw.csv", index=False)
    t.to_csv(out / "transactions_raw.csv", index=False)
    c.to_csv(out / "counties.csv", index=False)
    print(f"users_raw: {len(u):,} rows | transactions_raw: {len(t):,} rows | counties: {len(c)} rows")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/raw")
