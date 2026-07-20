"""Answers that exist in no single search result — only across records.

Question: "Which target accounts hired someone into a data/AI leadership
role last quarter?" No page contains this answer. It needs full role
histories (who started a matching role, and when) joined with
date-windowed news (the trigger event), which only works when the
retrieval layer hands back complete records. Run:

    python examples/cross_record_join.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from retrieval_tax.corpus import news_in_window, people_with_new_role

WINDOW = ("2026-04-01", "2026-06-30")  # "last quarter" for this corpus
LEADERSHIP_TITLES = ["data", "ai", "machine learning"]


def main() -> None:
    print(f"\nWindow: {WINDOW[0]} .. {WINDOW[1]}")
    print("Looking for: new data / AI leadership roles + a news trigger event\n")

    # Step 1 — people scope: full role histories, filter starts in window.
    movers = people_with_new_role(LEADERSHIP_TITLES, *WINDOW)

    # Step 2 — news scope: date-windowed articles, joined on organization.
    news = {n.org: n for n in news_in_window(*WINDOW)}

    # Step 3 — the join: only accounts where both records intersect.
    warm = []
    for person, role in movers:
        trigger = news.get(role.org)
        score = 2 if trigger else 1
        warm.append((score, person, role, trigger))
    warm.sort(key=lambda t: (-t[0], t[2].start))

    print(f"{'account':<24}{'new hire':<20}{'role':<28}{'started':<12}trigger event")
    print("-" * 108)
    for score, person, role, trigger in warm:
        trig = trigger.title if trigger else "(no coverage in window)"
        print(f"{role.org:<24}{person.name:<20}{role.title:<28}{role.start:<12}{trig}")

    print("\nSuggested first lines:")
    for score, person, role, trigger in warm:
        if trigger:
            print(
                f"  -> {role.org}: 'Congrats on bringing {person.name.split()[0]} in as "
                f"{role.title} — saw the {trigger.date} announcement about "
                f"{trigger.title.rstrip('.')}.'"
            )
    print(
        "\nNeither a SERP nor fragment-shaped search can produce this on the "
        "first pass:\nthey don't hold enough of each record to join them.\n"
    )


if __name__ == "__main__":
    main()
