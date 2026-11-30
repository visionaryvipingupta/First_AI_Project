import uuid
from typing import Literal
from pydantic import BaseModel
from src.extraction import extract_salary_slip
from src.extract_pan import extract_pan
from src.verify import route, route_pan
from src.audit import write_audit
from src.cross_check import cross_check
from class_library.schemas import UnderwriteRequest
from class_library.schemas import UnderwriteResponse
from pathlib import Path
from fastapi import FastAPI, HTTPException

app = FastAPI(title="Loan KYC Copilot (synthetic data only)")
BASE_DIR = Path(__file__).resolve().parent
# Move one level up and access data folder
DATA_DIR = BASE_DIR.parent / "data" / "Synthetic_data"
# PAN cards directory
SAL_SLIP_DIR = DATA_DIR  / "salary_slips"

# PAN cards directory
PAN_DIR = DATA_DIR  / "pan_cards"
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

@app.post("/underwrite-check",  response_model=UnderwriteResponse)
def underwrite_check(req: UnderwriteRequest):
    case_id = str(uuid.uuid4())[:8]
    req = get_json_data_from_file(req)  # Fetch the text from the file paths provided in the request
    slip_r = extract_salary_slip(req.salary_slip_text)
    pan_r = extract_pan(req.pan_text)

    reasons = []
    if slip_r["status"] != "ok":
        reasons.append(f"salary_slip: {slip_r.get('reason', 'extraction_failed')}")
    if pan_r["status"] != "ok":
        reasons.append(f"pan: {pan_r.get('reason', 'extraction_failed')}")

    if reasons:
        write_audit(case_id, "underwrite_check", "manual_review", reasons)
        return {"case_id": case_id, "route": "manual_review", "reasons": reasons}

    slip_route = route(slip_r["data"], req.salary_slip_text)
    pan_route = route_pan(pan_r["data"], req.pan_text)
    cross = cross_check(slip_r["data"], pan_r["data"])

    reasons += [f"salary_slip: {x}" for x in slip_route["reasons"]]
    reasons += [f"pan: {x}" for x in pan_route["reasons"]]
    reasons += [f"cross: {x}" for x in cross["reasons"]]
    final = "manual_review" if reasons else "auto"

    write_audit(case_id, "underwrite_check", final, reasons)
    return {"case_id": case_id, "route": final, "reasons": reasons,
            "salary_slip_route": slip_route["route"],
            "pan_route": pan_route["route"],
            "cross_route": cross["route"]}

def get_file_path(filename: str, folder: Path) -> Path:
    safe = Path(filename).name          # "..\\..\\.env" -> ".env", folders hat jaate hain
    if not safe.endswith(".txt"):
        raise HTTPException(status_code=400, detail="only .txt files allowed")
    p = folder / safe
    if not p.is_file():
        raise HTTPException(status_code=404, detail=f"file not found: {safe}")
    return p

def get_json_data_from_file(req: UnderwriteRequest) -> UnderwriteRequest:
    slip_path = get_file_path(req.salary_slip_text, SAL_SLIP_DIR)
    pan_path = get_file_path(req.pan_text, PAN_DIR)
    return UnderwriteRequest(
        salary_slip_text=slip_path.read_text(encoding="utf-8"),
        pan_text=pan_path.read_text(encoding="utf-8"),
    )