import pytest

from retrieval_tax import MemoryOnly, OwnedIndex, SearchLoop

QUESTION = "What was Y2K? Explain the millennium bug, the remediation, and the aftermath."


def test_memory_only_is_single_cheap_call():
    run = MemoryOnly().run(QUESTION)
    assert len(run.ledger.calls) == 1
    assert run.total_tokens < 1500


def test_owned_index_is_one_retrieval_one_call():
    run = OwnedIndex().run(QUESTION)
    assert len(run.ledger.calls) == 1  # document arrives ready; bill context once


def test_search_loop_calls_equal_hops():
    assert len(SearchLoop(hops=1).run(QUESTION).ledger.calls) == 1
    assert len(SearchLoop(hops=3).run(QUESTION).ledger.calls) == 3
    with pytest.raises(ValueError):
        SearchLoop(hops=0)


def test_cost_ordering_matches_the_experiment():
    """memory << one-hop search < owned index << three-hop search."""
    memory = MemoryOnly().run(QUESTION).total_tokens
    loop1 = SearchLoop(hops=1).run(QUESTION).total_tokens
    owned = OwnedIndex().run(QUESTION).total_tokens
    loop3 = SearchLoop(hops=3).run(QUESTION).total_tokens

    assert memory < loop1 < owned < loop3
    assert loop3 > 3 * owned  # the compounding gap the benchmark demonstrates


def test_loop_cost_compounds_not_linear():
    """3 hops must cost far more than 3x one hop: context re-billing."""
    loop1 = SearchLoop(hops=1).run(QUESTION).total_tokens
    loop3 = SearchLoop(hops=3).run(QUESTION).total_tokens
    assert loop3 > 2.0 * (3 * loop1) / 2  # strictly superlinear
    per_call = [c.prompt_tokens for c in SearchLoop(hops=3).run(QUESTION).ledger.calls]
    assert per_call == sorted(per_call) and per_call[0] < per_call[-1]
