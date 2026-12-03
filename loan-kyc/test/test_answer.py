from src.RAG import answer as A
from src.RAG.answer import PolicyAnswer


def _fake_retrieve(q, k=5):
    return [{"section_id": "2.1", "text": "Section 2.1 Age: minimum 21",
             "distance": 0.1, "via": "search"}]


def _fake_llm(data):
    def f(messages, schema):
        return {"status": "ok", "data": data, "fix_attempts": 0,
                "prompt_tokens": 0, "completion_tokens": 0}
    return f


def _run(monkeypatch, data):
    monkeypatch.setattr(A, "retrieve", _fake_retrieve)
    monkeypatch.setattr(A, "run_with_retry", _fake_llm(data))
    return A.answer_question("q")


def test_valid_answer_ok(monkeypatch):
    r = _run(monkeypatch, PolicyAnswer(can_answer=True, answer="21 years", citations=["2.1"]))
    assert r["status"] == "ok" and r["citations"] == ["2.1"]


def test_citation_not_in_context_is_rejected(monkeypatch):
    r = _run(monkeypatch, PolicyAnswer(can_answer=True, answer="x", citations=["9.9"]))
    assert r["status"] == "manual_review" and r["reason"] == "citation_not_in_context"


def test_cannot_answer_returns_idk(monkeypatch):
    r = _run(monkeypatch, PolicyAnswer(can_answer=False, answer="", citations=[]))
    assert r["status"] == "no_answer" and r["answer"] == A.IDK


def test_answer_without_citation_returns_idk(monkeypatch):
    r = _run(monkeypatch, PolicyAnswer(can_answer=True, answer="21 years", citations=[]))
    assert r["status"] == "no_answer"


def test_llm_failure_is_manual_review(monkeypatch):
    monkeypatch.setattr(A, "retrieve", _fake_retrieve)
    monkeypatch.setattr(A, "run_with_retry",
                        lambda m, s: {"status": "manual_review", "reason": "llm_unavailable"})
    r = A.answer_question("q")
    assert r["status"] == "manual_review" and r["reason"] == "llm_unavailable"