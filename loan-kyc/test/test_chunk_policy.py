from src.RAG.chunk_policy import chunk_policy


def _by_id():
    return {c["section_id"]: c for c in chunk_policy()}


def test_chunk_count_and_parent():
    chunks = chunk_policy()
    by_id = _by_id()
    assert len(chunks) == 41
    assert by_id["5.2"]["parent"] == "5"
    assert by_id["2.2.1"]["parent"] == "2.2"


def test_override_clauses_extracted_from_text():
    by_id = _by_id()
    assert by_id["8.6"]["overrides"] == "2.3,5.2"
    assert by_id["8.7"]["overrides"] == "7.1"


def test_plain_references_are_not_overrides():
    by_id = _by_id()
    assert "2.2" in by_id["8.6"]["references"]
    assert "2.2" not in by_id["8.6"]["overrides"]
    assert by_id["8.5"]["overrides"] == ""