from fastapi.testclient import TestClient
from api.api import app
from class_library.schemas import PanCard

client = TestClient(app)

def fake_pan_result(pan_value):
    def f(v, conf=1.0):
        return {"value": v, "confidence": conf, "evidence": None}
    card = PanCard(
        name={"value": "KUNAL BOSE", "confidence": 1.0, "evidence": "Name: KUNAL BOSE"},
        father_name={"value": "MUKESH BOSE", "confidence": 1.0, "evidence": "Father's Name: MUKESH BOSE"},
        date_of_birth={"value": "1972-09-25", "confidence": 1.0, "evidence": "Date of Birth: 25/09/1972"},
        pan_number={"value": pan_value, "confidence": 1.0, "evidence": f"PAN: {pan_value}"},
    )
    return {"status": "ok", "data": card, "fix_attempts": 0,
            "prompt_tokens": 0, "completion_tokens": 0}

DOC = ("Name: KUNAL BOSE\nFather's Name: MUKESH BOSE\n"
       "Date of Birth: 25/09/1972\nPAN: {pan}")

def test_extract_valid_pan_auto(monkeypatch):
    monkeypatch.setattr("api.api.extract_pan", lambda text: fake_pan_result("TGDCT5500H"))
    r = client.post("/extract", json={"doc_type": "pan", "text": DOC.format(pan="TGDCT5500H")})
    assert r.status_code == 200
    assert r.json()["route"] == "auto"

def test_extract_invalid_pan_manual_review(monkeypatch):
    monkeypatch.setattr("api.api.extract_pan", lambda text: fake_pan_result("BWKY55006S"))
    r = client.post("/extract", json={"doc_type": "pan", "text": DOC.format(pan="BWKY55006S")})
    assert r.json()["route"] == "manual_review"
    assert "pan_number: invalid format" in r.json()["reasons"]

def test_extract_llm_failure_is_manual_review_not_500(monkeypatch):
    monkeypatch.setattr("api.api.extract_pan",
                        lambda text: {"status": "manual_review", "reason": "llm_unavailable"})
    r = client.post("/extract", json={"doc_type": "pan", "text": "anything"})
    assert r.status_code == 200
    assert r.json()["route"] == "manual_review"
    assert r.json()["reasons"] == ["llm_unavailable"]

def test_extract_bad_doc_type_rejected():
    r = client.post("/extract", json={"doc_type": "passport", "text": "x"})
    assert r.status_code == 422