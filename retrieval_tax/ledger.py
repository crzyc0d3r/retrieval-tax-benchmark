"""Billing ledger: records what every LLM call costs.

The accounting rule this benchmark exists to demonstrate: an LLM API bills
the *entire prompt* on *every* call. In a multi-hop retrieval loop the
context grows each hop, so hop N re-bills everything that was read in hops
1..N-1. That compounding — not any single fetch — is where multi-hop web
search gets expensive.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .tokens import count_tokens


@dataclass
class Call:
    """One LLM invocation: what was sent, what came back, what it cost."""

    label: str
    prompt_tokens: int
    completion_tokens: int

    @property
    def total(self) -> int:
        return self.prompt_tokens + self.completion_tokens


@dataclass
class TokenLedger:
    """Accumulates :class:`Call` records for one strategy run."""

    calls: list[Call] = field(default_factory=list)

    def record(self, label: str, prompt_text: str, completion_text: str) -> Call:
        call = Call(
            label=label,
            prompt_tokens=count_tokens(prompt_text),
            completion_tokens=count_tokens(completion_text),
        )
        self.calls.append(call)
        return call

    @property
    def total_tokens(self) -> int:
        return sum(c.total for c in self.calls)

    def summary(self) -> str:
        lines = [f"{'call':<28}{'prompt':>10}{'output':>10}{'total':>10}"]
        for c in self.calls:
            lines.append(
                f"{c.label:<28}{c.prompt_tokens:>10}{c.completion_tokens:>10}{c.total:>10}"
            )
        lines.append(f"{'TOTAL BILLED':<28}{'':>10}{'':>10}{self.total_tokens:>10}")
        return "\n".join(lines)
