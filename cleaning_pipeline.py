"""Cleaning pipeline for the mobile-money agent transaction extract."""
import numpy as np
import pandas as pd


def clean_agent_data(txns, agents):
    """Clean the agent transaction extract and merge it with the agent register.

    Steps (all rule-based, no hard-coded rows):
      1. Uniqueness   - drop repeated txn_id values (keep first).
      2. Consistency  - standardise txn_type to 'Deposit' / 'Withdrawal'.
      3. Validity     - amount -> numeric (invalid text -> NaN); txn_date
                        '/' and '-' formats -> datetime.
      4. Outliers     - flag amounts above Q3 + 1.5*IQR (is_outlier). Flagged
                        rows are kept, never deleted.
      5. Completeness - impute missing/invalid amounts with the median valid
                        amount for the same txn_type; set amount_imputed.
      6. Merge        - LEFT join to agents; unknown agents kept with
                        county 'Unknown' and unknown_agent = True.

    Parameters
    ----------
    txns : pd.DataFrame   raw agent_transactions extract
    agents : pd.DataFrame agent register (agent_id, county, onboarded)

    Returns
    -------
    clean_df : pd.DataFrame
    log : pd.DataFrame  columns [step, rule, rows_affected]
    """
    df = txns.copy()
    log = []

    def note(step, rule, n):
        log.append({"step": step, "rule": rule, "rows_affected": int(n)})

    # 1. Uniqueness
    n0 = len(df)
    df = df.drop_duplicates(subset="txn_id", keep="first").copy()
    note("Uniqueness", "Removed duplicate txn_id rows (keep first)", n0 - len(df))

    # 2. Consistency
    raw_type = df["txn_type"]
    df["txn_type"] = raw_type.str.strip().str.lower().map(
        {"deposit": "Deposit", "withdrawal": "Withdrawal"})
    note("Consistency", "txn_type trimmed and standardised to Deposit/Withdrawal",
         (raw_type != df["txn_type"]).sum())
    note("Consistency", "txn_type values that could not be mapped (should be 0)",
         df["txn_type"].isna().sum())

    # 3. Validity and types
    amt_raw = df["amount"]
    df["amount"] = pd.to_numeric(amt_raw, errors="coerce")
    note("Validity", "amount missing (NaN) before cleaning", amt_raw.isna().sum())
    note("Validity", "amount non-numeric text coerced to NaN",
         (amt_raw.notna() & df["amount"].isna()).sum())

    d_raw = df["txn_date"].astype(str)
    slash = d_raw.str.contains("/")
    df["txn_date"] = pd.to_datetime(d_raw.str.replace("/", "-"),
                                    format="%Y-%m-%d", errors="coerce")
    note("Validity", "txn_date with '/' separator converted to ISO", slash.sum())
    note("Validity", "txn_date unparseable (should be 0)", df["txn_date"].isna().sum())

    # 4. Outliers (IQR on valid amounts)
    q1, q3 = df["amount"].quantile([0.25, 0.75])
    upper = q3 + 1.5 * (q3 - q1)
    df["is_outlier"] = df["amount"] > upper
    note("Outliers", f"amount > Q3+1.5*IQR ({upper:,.0f}) flagged, kept",
         df["is_outlier"].sum())
    note("Outliers", "amount exactly 250,000 (suspected placeholder/entry error)",
         (df["amount"] == 250000).sum())

    # 5. Completeness
    df["amount_imputed"] = df["amount"].isna()
    med = df.loc[~df["is_outlier"], :].groupby("txn_type")["amount"].median()
    df["amount"] = df["amount"].fillna(df["txn_type"].map(med))
    note("Completeness", "missing/invalid amount imputed with median by txn_type",
         df["amount_imputed"].sum())

    # 6. Merge
    before = len(df)
    df = df.merge(agents[["agent_id", "county", "onboarded"]],
                  on="agent_id", how="left", validate="m:1")
    df["unknown_agent"] = df["county"].isna()
    df["county"] = df["county"].fillna("Unknown")
    note("Merge", f"left join kept all rows ({before} -> {len(df)})", 0)
    note("Merge", "transactions with agent_id not in register (county=Unknown)",
         df["unknown_agent"].sum())

    df["txn_date"] = df["txn_date"].dt.strftime("%Y-%m-%d")
    return df, pd.DataFrame(log)