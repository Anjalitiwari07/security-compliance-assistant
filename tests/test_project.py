import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from assistant import answer, grounding_check
from controls_data import load_controls
from retriever import TfidfRetriever, tokenize


def make():
    docs = load_controls()
    return docs, TfidfRetriever(docs)


def test_controls_cover_four_frameworks():
    docs, _ = make()
    assert len(docs) >= 30
    assert {d["framework"] for d in docs} == {
        "NIST SP 800-53", "CIS Controls", "OWASP Top 10", "SOC 2"}


def test_tokenize_removes_stopwords():
    assert "the" not in tokenize("the audit logs")


def test_injection_maps_to_owasp_a03():
    _, retriever = make()
    results = retriever.search("SQL injection in search parameter", k=3)
    assert results[0][1]["id"] == "OWASP-A03"


def test_gap_words_are_flagged():
    _, retriever = make()
    q = "backups exist but restore not tested, no evidence"
    out = answer(q, retriever.search(q, k=5))
    assert out["gap_flags"]
    assert out["grounded"] is True


def test_low_confidence_flags_gap_not_guess():
    out = answer("quantum banana spaceship", [])
    assert out["grounded"] is False
    assert "low retrieval confidence" in out["gap_flags"]


def test_grounding_check_catches_fake_citation():
    assert grounding_check({"citations": ["FAKE-1"]}, {"CIS-1"}) is False
    assert grounding_check({"citations": ["CIS-1"]}, {"CIS-1"}) is True
