"""The three retrieval strategies under test.

Each strategy answers the same question through a different retrieval
shape and returns the ledger of what it cost:

* :class:`MemoryOnly`   — no retrieval at all (the floor).
* :class:`OwnedIndex`   — one call to an index that pre-crawled and cleaned
  the web ahead of time; the full document arrives ready to read.
* :class:`SearchLoop`   — SERP + fetch + scrape, iterated. Every hop
  re-bills the entire growing context, which is where the cost compounds.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import corpus
from .agent import FINAL_ANSWER, PLAN_NOTE, MockAgent, strip_html
from .ledger import TokenLedger


@dataclass
class RunResult:
    strategy: str
    answer: str
    ledger: TokenLedger

    @property
    def total_tokens(self) -> int:
        return self.ledger.total_tokens


class MemoryOnly:
    """Answer straight from model weights: the zero-retrieval baseline."""

    name = "memory-only"

    def run(self, question: str) -> RunResult:
        ledger = TokenLedger()
        agent = MockAgent(ledger)
        answer = agent.call("answer (from memory)", question, FINAL_ANSWER)
        return RunResult(self.name, answer, ledger)


class OwnedIndex:
    """One retrieval call returns the finished document; one call to answer.

    The index paid the crawling/cleaning cost ahead of time, so the agent
    never reads HTML, never re-fetches, and bills its context exactly once.
    """

    name = "owned-index"

    def run(self, question: str, scope: str = "wiki") -> RunResult:
        ledger = TokenLedger()
        agent = MockAgent(ledger)
        doc = corpus.owned_index_search(question, scope=scope)
        context = f"Question: {question}\n\n[retrieved document]\n{doc.title}\n\n{doc.text}"
        answer = agent.call("answer (doc in context)", context, FINAL_ANSWER)
        return RunResult(self.name, answer, ledger)


class SearchLoop:
    """SERP search + fetch + scrape, iterated for ``hops`` rounds.

    Hop k's LLM call carries everything accumulated in hops 1..k, so the
    bill is quadratic-ish in practice: by the third pass the agent is
    mostly paying to carry pages it already read.
    """

    name = "search-loop"

    def __init__(self, hops: int = 3):
        if hops < 1:
            raise ValueError("hops must be >= 1")
        self.hops = hops

    def run(self, question: str) -> RunResult:
        ledger = TokenLedger()
        agent = MockAgent(ledger)
        context_parts = [f"Question: {question}"]

        results = corpus.serp_search(question, k=3)
        serp_block = "\n".join(f"- {r.title} | {r.url} | {r.snippet}" for r in results)
        context_parts.append(f"[search results]\n{serp_block}")

        for hop in range(1, self.hops + 1):
            url = results[min(hop - 1, len(results) - 1)].url
            raw = corpus.fetch(url)
            scraped = strip_html(raw)
            context_parts.append(f"[fetched page {hop}: {url}]\n{scraped}")
            context = "\n\n".join(context_parts)
            is_last = hop == self.hops
            completion = FINAL_ANSWER if is_last else PLAN_NOTE
            label = f"hop {hop} " + ("answer" if is_last else "read + plan next hop")
            agent.call(label, context, completion)

        return RunResult(f"{self.name}({self.hops} hop{'s' if self.hops > 1 else ''})",
                         FINAL_ANSWER, ledger)
