from typing import Generic, TypeVar
from pydantic import BaseModel, Field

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