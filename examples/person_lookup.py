"""One lookup, three retrieval shapes: directions vs fragments vs a document.

Runs the same person query through a SERP-shaped search (links), a
neural/semantic search (highlight fragments), and an owned index people
scope (the complete structured record), and shows what the agent is
holding after one call in each case. Run:

    python examples/person_lookup.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from retrieval_tax import count_tokens
from retrieval_tax.corpus import neural_search, owned_index_search, serp_search

QUERY = "Elena Voss machine learning director Tessellate"


def main() -> None:
    print(f"\nLookup: {QUERY!r}\n")

    print("1) SERP-shaped search — the agent got a list of tabs, not an answer:")
    for r in serp_search(QUERY):
        print(f"   - {r.title}\n     {r.url}")
    print("   -> next step required: fetch + scrape each URL before reasoning.\n")

    frags = neural_search(QUERY)
    print("2) Neural search — right person, but as highlight fragments:")
    for f in frags:
        print(f"   {f}")
    print("   -> full record still needs another call.\n")

    doc = owned_index_search(QUERY, scope="people")
    print("3) Owned index (people scope) — one call, complete record:")
    for line in doc.text.splitlines():
        print(f"   {line}")
    print(
        f"\n   tokens now in context: {count_tokens(doc.text)} — and the agent "
        "can go straight to reasoning.\n"
    )


if __name__ == "__main__":
    main()
