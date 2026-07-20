# retrieval-tax-benchmark

A reproducible, dependency-free benchmark of the **retrieval tax**: the tokens an
agent burns preparing content before it can reason. It answers one question three
ways and counts every billed token:

1. **Memory only** — the model answers from its weights. The floor.
2. **Search loop** — SERP results (links + ~30-word snippets), then fetch the page,
   scrape the HTML, decide the next hop, repeat. The default shape of "agent + web
   search tool".
3. **Owned index** — a search service that crawled and cleaned pages *ahead of
   time*, so one call returns the finished document.

The question is deliberately one any model already knows ("What was Y2K?"), so the
reasoning cost is constant across strategies and every extra token is attributable
purely to retrieval. The punchline: a typical search API hands the agent a *table
of contents*, not the web — and because each hop of the loop re-bills the entire
growing context, a multi-hop search loop ends up costing several times more than
receiving the full document once. Real-world owned-index products (e.g.
[Seltz](https://seltz.ai/)) exist for exactly this reason; this repo simulates the
economics locally, offline, and for free.

## Sample output

```
strategy                 llm calls   billed tokens   vs cheapest retrieval
--------------------------------------------------------------------------
memory-only                      1             ...              (baseline)
search-loop(1 hop)               1             ...                    1.0x
owned-index                      1             ...                    ~2x
search-loop(3 hops)              3             ...                  >4x owned's gap
```

(Absolute numbers depend on the tokenizer — `tiktoken` if installed, a chars/4
heuristic otherwise — and on the bundled corpus. The *ordering* and the
compounding are the point, and are asserted by the test suite.)

## Code map

| Path | Responsibility |
|---|---|
| `retrieval_tax/tokens.py` | Token counting (`tiktoken` if available, chars/4 fallback). |
| `retrieval_tax/ledger.py` | `TokenLedger`/`Call`: bills the **entire prompt on every call**, the rule that makes multi-hop loops compound. |
| `retrieval_tax/corpus.py` | The miniature "web": raw HTML pages (nav/ads/footer boilerplate included), synthetic people + news records, and the four retrieval surfaces — `serp_search`, `fetch`, `neural_search`, `owned_index_search` (+ windowed people/news scopes). |
| `retrieval_tax/agent.py` | Deterministic mock agent (fixed-size plan/answer text) and the naive `strip_html` scraper that keeps boilerplate, as scrapers do. |
| `retrieval_tax/strategies.py` | The three strategies: `MemoryOnly`, `OwnedIndex`, `SearchLoop(hops=N)`. Each returns a `RunResult` with its ledger. |
| `examples/benchmark_y2k.py` | The headline token experiment (add `--detail` for per-call ledgers). |
| `examples/person_lookup.py` | One lookup, three shapes: links vs highlight fragments vs a complete structured record. |
| `examples/cross_record_join.py` | Answers that exist in **no single result**: joins full role histories with date-windowed news to rank warm accounts. |
| `tests/` | Asserts the cost ordering, the superlinear compounding, and the shape of every retrieval surface. |

How the pieces fit: strategies call the corpus's retrieval surfaces, feed whatever
comes back through the mock agent, and the ledger records what each call carried.
The examples are thin scripts over those three layers.

## Architecture

```mermaid
flowchart LR
    Q[Question] --> S{Strategy}
    S -->|memory-only| A[MockAgent]
    S -->|search loop| SERP[serp_search<br/>links + snippets]
    SERP --> F[fetch url<br/>raw HTML] --> SC[strip_html<br/>boilerplate survives] --> A
    A -->|context too thin| SERP
    S -->|owned index| OI[owned_index_search<br/>pre-crawled, cleaned] --> A
    A --> L[(TokenLedger<br/>bills full prompt<br/>every call)]
    L --> R[Comparison table]
```

## Run it

```bash
python examples/benchmark_y2k.py            # the token experiment
python examples/benchmark_y2k.py --detail   # per-call ledgers
python examples/person_lookup.py            # directions vs fragments vs document
python examples/cross_record_join.py        # the cross-record join
python -m pytest tests/ -q                  # verify orderings hold
```

No runtime dependencies. Optional: `pip install tiktoken` for GPT-style token
counts, `pip install pytest` to run the tests.

## What generalizes (and what doesn't)

The corpus is tiny and synthetic, so absolute token counts are illustrative. What
does generalize is the mechanism: (a) SERP-shaped tools return pointers, so the
agent pays fetch + scrape on every call; (b) each hop re-bills all prior context,
so loop cost grows superlinearly with hops; (c) a pre-cleaned document costs more
than a snippet on hop one but wins as soon as the loop iterates. In practice the
two shapes chain: open web search for *discovery* (what exists, what changed
today), an owned index for *depth* (the complete record in one hop).
