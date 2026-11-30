from typing import Generic, TypeVar
from pydantic import BaseModel, Field
from typing import Literal

T = TypeVar("T")

class Extracted(BaseModel, Generic[T]):
    value: T | None = None
    confidence: float = Field(ge=0, le=1)
    evidence: str | None = None   # document se exact quote

class SalarySlip(BaseModel):
    employee_name: Extracted[str]
    employer_name: Extracted[str]
    pay_month: Extracted[str]        # "2026-10"
    gross_salary: Extracted[int]     # rupees, integer
    total_deductions: Extracted[int]
    net_salary: Extracted[int]

class PanCard(BaseModel):
    name: Extracted[str]
    father_name: Extracted[str]
    date_of_birth: Extracted[str]   # YYYY-MM-DD
    pan_number: Extracted[str]

class UnderwriteRequest(BaseModel):
    salary_slip_text: str
    pan_text: str

class ExtractRequest(BaseModel):
    doc_type: Literal["salary_slip", "pan"]
    text: str

class UnderwriteResponse(BaseModel):
    case_id: str
    route: str
    reasons: list[str]
    salary_slip_route: str | None = None
    pan_route: str | None = None
    cross_route: str | None = None