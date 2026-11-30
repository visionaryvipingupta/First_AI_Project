import uuid
from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel
from src.extraction import extract_salary_slip
from src.extract_pan import extract_pan
from src.verify import route, route_pan
from src.audit import write_audit

app = FastAPI(title="Loan KYC Copilot (synthetic data only)")

class ExtractRequest(BaseModel):
    doc_type: Literal["salary_slip", "pan"]
    text: str

@app.post("/extract")
def extract(req: ExtractRequest):
    doc_id = str(uuid.uuid4())[:8]
    if req.doc_type == "salary_slip":
        r = extract_salary_slip(req.text)
        router = route
    else:
        r = extract_pan(req.text)
        router = route_pan

    if r["status"] != "ok":
        write_audit(doc_id, req.doc_type, "manual_review", [r.get("reason", "extraction_failed")])
        return {"doc_id": doc_id, "route": "manual_review",
                "reasons": [r.get("reason", "extraction_failed")], "data": None}

    decision = router(r["data"], req.text)
    write_audit(doc_id, req.doc_type, decision["route"], decision["reasons"],
                {"prompt_tokens": r["prompt_tokens"], "completion_tokens": r["completion_tokens"]})
    return {"doc_id": doc_id, "route": decision["route"],
            "reasons": decision["reasons"], "data": r["data"].model_dump()}