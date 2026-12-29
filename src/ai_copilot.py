import os
import pandas as pd
from google import genai


def ask_policy_copilot(
    user_question: str,
    plan_row: pd.Series,
    denial_breakdown: pd.DataFrame,
    api_key: str | None = None,
) -> str:
    key = api_key or os.environ.get("GEMINI_API_KEY")
    if not key:
        raise ValueError("Missing GEMINI_API_KEY. Set it as an environment variable or pass it in the app sidebar.")

    client = genai.Client(api_key=key)

    in_net = plan_row.get("Issuer_Denial_Rate_In_Network_Pct")
    out_net = plan_row.get("Issuer_Denial_Rate_Out_Of_Network_Pct")
    in_net_str = f"{in_net:.2f}%" if pd.notna(in_net) else "N/A"
    out_net_str = f"{out_net:.2f}%" if pd.notna(out_net) else "N/A"

    reasons_text = (
        denial_breakdown[["Denial_Reason", "Network_Type", "Denied_Claims_Count"]]
        .head(10)
        .to_string(index=False)
        if not denial_breakdown.empty
        else "No itemized plan-level denial counts reported."
    )

    context = f"""
    Insurer: {plan_row.get('Issuer_Name')} ({plan_row.get('State')})
    Plan ID: {plan_row.get('Plan_ID')} | Type: {plan_row.get('Plan_Type')} | Metal: {plan_row.get('Metal_Level')}
    In-Network Denial Rate: {in_net_str}
    Out-of-Network Denial Rate: {out_net_str}
    Policy URL: {plan_row.get('URL_Claims_Payment_Policies')}

    Top Denial Reasons for this Plan:
    {reasons_text}
    """

    prompt = f"""
    You are a Healthcare RCM & Claims Appeal Specialist.
    Answer the user's question ONLY using the CMS Transparency in Coverage data below.
    Do not invent numbers. Provide actionable appeal steps and a concise documentation checklist where relevant.

    DATA:
    {context}

    QUESTION:
    {user_question}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    return response.text