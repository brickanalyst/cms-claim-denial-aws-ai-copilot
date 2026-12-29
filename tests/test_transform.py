from pathlib import Path
import pandas as pd

CLEAN_DIR = Path("data/clean")


def test_clean_files_exist():
    assert (CLEAN_DIR / "fact_plan_claims_clean.csv").exists()
    assert (CLEAN_DIR / "fact_denial_reasons_long.csv").exists()


def test_plan_claims_schema_and_rates():
    df = pd.read_csv(CLEAN_DIR / "fact_plan_claims_clean.csv")
    assert len(df) > 4000
    assert df["State"].str.len().eq(2).all()

    in_net = df["Issuer_Denial_Rate_In_Network_Pct"].dropna()
    assert (in_net >= 0).all() and (in_net <= 100).all()


def test_denial_reasons_nonzero():
    df = pd.read_csv(CLEAN_DIR / "fact_denial_reasons_long.csv")
    assert len(df) > 0
    assert (df["Denied_Claims_Count"] > 0).all()
    assert set(df["Network_Type"].unique()).issubset({"In-Network", "Out-of-Network", "Other"})