from retrieval_tax.ledger import TokenLedger
from retrieval_tax.tokens import count_tokens


def test_count_tokens_monotonic():
    assert count_tokens("") == 0
    assert count_tokens("word") >= 1
    assert count_tokens("a much longer sentence " * 20) > count_tokens("short one")


def test_ledger_records_and_sums():
    ledger = TokenLedger()
    a = ledger.record("first", "p" * 400, "c" * 40)
    b = ledger.record("second", "p" * 800, "c" * 40)
    assert len(ledger.calls) == 2
    assert ledger.total_tokens == a.total + b.total
    assert b.prompt_tokens > a.prompt_tokens  # bigger prompt bills more


def test_growing_context_rebills():
    """Hop N's prompt contains hops 1..N-1, so per-call cost must rise."""
    ledger = TokenLedger()
    context = "question"
    prev = 0
    for hop in range(3):
        context += " new page content " * 50
        call = ledger.record(f"hop{hop}", context, "plan")
        assert call.prompt_tokens > prev
        prev = call.prompt_tokens
    assert ledger.total_tokens > prev  # cumulative > any single call


def test_summary_contains_total():
    ledger = TokenLedger()
    ledger.record("x", "prompt text", "completion")
    assert "TOTAL BILLED" in ledger.summary()
