from pathlib import Path
import duckdb
import pandas as pd

CLEAN_DIR = Path("data/clean")


def get_state_summary() -> pd.DataFrame:
    plans_path = (CLEAN_DIR / "fact_plan_claims_clean.csv").as_posix()
    query = f"""
        SELECT
            State,
            COUNT(*) AS plan_count,
            ROUND(AVG(Issuer_Denial_Rate_In_Network_Pct), 2) AS avg_in_network_denial_pct,
            ROUND(AVG(Issuer_Denial_Rate_Out_Of_Network_Pct), 2) AS avg_out_network_denial_pct
        FROM read_csv_auto('{plans_path}')
        WHERE State IS NOT NULL
        GROUP BY State
        ORDER BY plan_count DESC
    """
    return duckdb.sql(query).df()


def get_top_denial_reasons(state: str | None = None, limit: int = 10) -> pd.DataFrame:
    reasons_path = (CLEAN_DIR / "fact_denial_reasons_long.csv").as_posix()
    where_clause = f"WHERE State = '{state}'" if state else ""
    query = f"""
        SELECT
            Denial_Reason,
            Network_Type,
            SUM(Denied_Claims_Count) AS total_denied_claims
        FROM read_csv_auto('{reasons_path}')
        {where_clause}
        GROUP BY Denial_Reason, Network_Type
        ORDER BY total_denied_claims DESC
        LIMIT {limit}
    """
    return duckdb.sql(query).df()


if __name__ == "__main__":
    print("=== Top 10 States by Plan Count ===")
    print(get_state_summary().head(10).to_string(index=False))
    print("\n=== Top 10 Denial Reasons (Florida) ===")
    print(get_top_denial_reasons(state="FL").to_string(index=False))