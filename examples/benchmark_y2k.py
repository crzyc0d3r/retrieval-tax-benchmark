"""The headline experiment: one question, three retrieval strategies.

The question ("What was Y2K?") is deliberately something a model already
knows from training, so the thinking cost is constant and every extra
token is pure retrieval tax. Run:

    python examples/benchmark_y2k.py [--detail]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from retrieval_tax import MemoryOnly, OwnedIndex, SearchLoop

QUESTION = "What was Y2K? Explain the millennium bug, the remediation, and the aftermath."


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--detail", action="store_true", help="print per-call ledgers")
    args = parser.parse_args()

    runs = [
        MemoryOnly().run(QUESTION),
        SearchLoop(hops=1).run(QUESTION),
        OwnedIndex().run(QUESTION),
        SearchLoop(hops=3).run(QUESTION),
    ]

    baseline = runs[0].total_tokens
    cheapest_retrieval = min(r.total_tokens for r in runs[1:])

    print(f"\nQuestion: {QUESTION}\n")
    header = f"{'strategy':<24}{'llm calls':>10}{'billed tokens':>16}{'vs cheapest retrieval':>24}"
    print(header)
    print("-" * len(header))
    for r in runs:
        mult = r.total_tokens / cheapest_retrieval
        note = "(baseline)" if r.total_tokens == baseline else f"{mult:>4.1f}x"
        print(f"{r.strategy:<24}{len(r.ledger.calls):>10}{r.total_tokens:>16,}{note:>24}")

    print(
        "\nWhy the loop compounds: every hop re-bills the entire growing context,"
        "\nso by the third pass the agent is mostly paying to carry pages it"
        "\nalready read. The owned index paid the crawl/clean cost ahead of time,"
        "\nso the full document is present on the first (and only) call.\n"
    )

    if args.detail:
        for r in runs:
            print(f"=== {r.strategy} ===")
            print(r.ledger.summary())
            print()


if __name__ == "__main__":
    main()
