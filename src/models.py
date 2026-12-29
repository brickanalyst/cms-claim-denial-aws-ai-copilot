from typing import Optional
from pydantic import BaseModel, Field


class PlanClaimsRecord(BaseModel):
    Market_Segment: str
    State: str = Field(..., min_length=2, max_length=2)
    Issuer_Name: str
    Plan_ID: str
    Plan_Type: Optional[str] = None
    Metal_Level: Optional[str] = None
    Issuer_Denial_Rate_In_Network_Pct: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    Issuer_Denial_Rate_Out_Of_Network_Pct: Optional[float] = Field(default=None, ge=0.0, le=100.0)