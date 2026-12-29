import re
from pathlib import Path
import numpy as np
import pandas as pd

CMS_MARKERS = {"*", "**", "***", "N/A", "n/a", "Missing URL", ""}

SHEETS = {
    "Ind_QHP": "Transparency 2027 - Ind QHP",
    "Ind_SADP": "Transparency 2027 - Ind SADP",
    "SHOP": "Transparency 2027 - SHOP",
}

ID_COLS = [
    "Market_Segment", "Individual/SHOP", "Exchange_Type", "State",
    "Issuer_Name", "Issuer_ID", "Is_Issuer_New_to_Exchange?(Yes_or_No)",
    "SADP_Only", "Plan_ID", "Plan_Type", "QHP_or_SADP?", "Metal_Level",
    "URL_Claims_Payment_Policies", "Rate_Review", "Financial_Information",
]


def load_cms_sheet(path: Path, sheet_name: str, market_label: str) -> pd.DataFrame:
    # Row 0 = title, Row 1 = legend, Row 2 = actual header -> header=2
    df = pd.read_excel(path, sheet_name=sheet_name, header=2, dtype=str)
    df.columns = [re.sub(r"\s+", "_", str(c).strip()) for c in df.columns]
    df["Market_Segment"] = market_label
    return df


def transform_cms_puf(input_path: Path, output_dir: Path) -> None:
    dfs = [load_cms_sheet(input_path, sname, label) for label, sname in SHEETS.items()]
    raw_df = pd.concat(dfs, ignore_index=True)

    id_cols = [c for c in ID_COLS if c in raw_df.columns]
    num_cols = [c for c in raw_df.columns if c not in id_cols]

    clean_df = raw_df.copy()
    for c in num_cols:
        vals = clean_df[c].astype(str).str.strip()
        clean_df[c] = pd.to_numeric(
            vals.where(~vals.isin(CMS_MARKERS) & ~vals.str.lower().eq("nan")),
            errors="coerce",
        )

    clean_df["Issuer_Denial_Rate_In_Network_Pct"] = np.where(
        clean_df["Issuer_Claims_Received_In_Network"] > 0,
        (clean_df["Issuer_Claims_Denied_In_Network"] / clean_df["Issuer_Claims_Received_In_Network"]) * 100,
        np.nan,
    )
    clean_df["Issuer_Denial_Rate_Out_Of_Network_Pct"] = np.where(
        clean_df["Issuer_Claims_Received_Out_Of_Network"] > 0,
        (clean_df["Issuer_Claims_Denied_Out_Of_Network"] / clean_df["Issuer_Claims_Received_Out_Of_Network"]) * 100,
        np.nan,
    )

    # Unpivot Plan_Number_Claims_Denied_* columns into long format
    denial_cols = [c for c in num_cols if c.startswith("Plan_Number_Claims_Denied_")]
    keep_cols = ["Market_Segment", "State", "Issuer_Name", "Issuer_ID", "Plan_ID", "Plan_Type", "Metal_Level"]

    long_denials = clean_df[keep_cols + denial_cols].melt(
        id_vars=keep_cols,
        value_vars=denial_cols,
        var_name="Denial_Reason_Raw",
        value_name="Denied_Claims_Count",
    )
    long_denials["Network_Type"] = np.where(
        long_denials["Denial_Reason_Raw"].str.contains("Out_Of_Network", case=False),
        "Out-of-Network",
        np.where(long_denials["Denial_Reason_Raw"].str.contains("In_Network", case=False), "In-Network", "Other"),
    )
    long_denials["Denial_Reason"] = (
        long_denials["Denial_Reason_Raw"]
        .str.replace("Plan_Number_Claims_Denied_", "", regex=False)
        .str.replace("Due_To_", "", regex=False)
        .str.replace("_In_Network", "", regex=False)
        .str.replace("_Out_Of_Network", "", regex=False)
        .str.replace("_", " ")
        .str.strip()
    )
    long_denials_nonzero = long_denials[long_denials["Denied_Claims_Count"].fillna(0) > 0].copy()

    output_dir.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(output_dir / "fact_plan_claims_clean.csv", index=False)
    long_denials_nonzero.to_csv(output_dir / "fact_denial_reasons_long.csv", index=False)

    print(f"Saved fact_plan_claims_clean.csv: {clean_df.shape}")
    print(f"Saved fact_denial_reasons_long.csv: {long_denials_nonzero.shape}")


if __name__ == "__main__":
    transform_cms_puf(
        input_path=Path("data/raw/transparency_in_coverage_PUF.xlsx"),
        output_dir=Path("data/clean"),
    )