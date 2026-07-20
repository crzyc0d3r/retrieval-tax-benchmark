"""A deterministic mock agent, so the benchmark is reproducible and free.

The point of the experiment is to measure *retrieval* cost, not model
quality, so the "LLM" here is scripted: it always produces a plan of a
fixed size and a final answer of a fixed size. What varies between
strategies — and what the ledger captures — is the context each call has
to carry.

The benchmark question is deliberately one any model already knows from
training ("What was Y2K?"), so the reasoning cost is identical across
runs and every extra token is attributable purely to retrieval.
"""
from __future__ import annotations

from dataclasses import dataclass

from .ledger import TokenLedger

SYSTEM_PROMPT = (
    "You are a research agent. Use the provided context to answer the user's "
    "question accurately and concisely. If the context is insufficient, state "
    "what to search for next."
)

# A fixed-size stand-in for the model's final answer (~120 tokens' worth).
FINAL_ANSWER = (
    "Y2K, the Year 2000 problem or millennium bug, was a class of software "
    "defects caused by storing years as two digits to save memory, so 2000 "
    "read as 00 and could be interpreted as 1900. It threatened date "
    "arithmetic in banking, utilities, transport, and embedded systems. A "
    "global remediation program through the late 1990s — field expansion, "
    "windowing, and mass testing, at an estimated cost of several hundred "
    "billion dollars — meant the rollover passed with only scattered minor "
    "failures, leaving a lasting debate over whether the threat was "
    "overstated or the fix simply worked, plus durable lessons about "
    "software inventory and preventive maintenance."
)

PLAN_NOTE = (
    "The snippets alone are too thin to answer responsibly; fetching the "
    "most promising result and reading it before deciding the next hop."
)


def strip_html(html: str) -> str:
    """Naive tag-stripping, as a scraper-first tool would do.

    Deliberately imperfect: boilerplate text (nav labels, ads, footer,
    comments prompts) survives, because that is exactly the junk an agent
    pays to read when it scrapes pages itself.
    """
    out: list[str] = []
    in_tag = False
    for ch in html:
        if ch == "<":
            in_tag = True
        elif ch == ">":
            in_tag = False
            out.append(" ")
        elif not in_tag:
            out.append(ch)
    return " ".join("".join(out).split())


@dataclass
class MockAgent:
    """Bills every call against a ledger, exactly as an API would."""

    ledger: TokenLedger

    def call(self, label: str, context: str, completion: str) -> str:
        """One LLM invocation: prompt = system + full accumulated context."""
        prompt = f"{SYSTEM_PROMPT}\n\n{context}"
        self.ledger.record(label, prompt, completion)
        return completion
