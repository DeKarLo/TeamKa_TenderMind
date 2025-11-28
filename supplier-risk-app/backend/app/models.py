from pydantic import BaseModel, Field
from typing import List, Optional

class SearchRequest(BaseModel):
    query: str = Field(..., description="Search query in natural language")
    top_k: int = Field(default=5, ge=1, le=20, description="Number of results to return")

class RiskMetric(BaseModel):
    score: float = Field(..., description="Risk score between 0 and 1")
    description: str = Field(..., description="Human-readable description")
    level: str = Field(..., description="Risk level: low, medium, high")

class SupplierInfo(BaseModel):
    bin: str
    name_rus: str
    dumping_ratio: float
    act_overdue: float
    reject_rate: float
    overprice_frequency: float
    underprice_frequency: float
    winRate: float
    years_on_market: int
    bad_flag: int

class SupplierAssessment(BaseModel):
    supplier_info: SupplierInfo
    risks: dict
    ai_assessment: str
    overall_risk_level: str

class SearchResponse(BaseModel):
    bins: List[str]
    count: int

class HealthResponse(BaseModel):
    status: str
    message: str
