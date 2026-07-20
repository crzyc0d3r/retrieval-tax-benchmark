"""A self-contained miniature "web" the benchmark retrieves from.

Three views of the same underlying content, mirroring the three retrieval
shapes an agent can be handed:

* ``serp_search``       -> links + ~30-word snippets (a table of contents)
* ``fetch``             -> the raw HTML of one page (boilerplate included)
* ``neural_search``     -> highlight fragments of matching records
* ``owned_index_search``-> one pre-cleaned, complete document per query

All people, companies, and news items are synthetic. The Y2K article text
is factual background prose written for this corpus.
"""
from __future__ import annotations

import textwrap
from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# Page model
# ---------------------------------------------------------------------------


@dataclass
class Page:
    url: str
    title: str
    clean_text: str  # what a careful human-grade extractor would keep
    html: str = ""  # raw page as served (built in _finalise)


@dataclass
class SerpResult:
    title: str
    url: str
    snippet: str


@dataclass
class CleanDocument:
    """What an owned index returns: the finished, readable document."""

    title: str
    text: str
    source_urls: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Raw-page synthesis: wrap clean text in the boilerplate a real fetch drags in
# ---------------------------------------------------------------------------

_NAV = (
    "<nav><ul><li><a href='/'>Home</a></li><li><a href='/tech'>Technology</a></li>"
    "<li><a href='/history'>History</a></li><li><a href='/newsletter'>Newsletter</a></li>"
    "<li><a href='/about'>About</a></li><li><a href='/contact'>Contact</a></li></ul></nav>"
)

_SIDEBAR = (
    "<aside class='sidebar'><h3>Trending now</h3><ul>"
    "<li><a href='/a1'>Ten productivity apps you should try this year</a></li>"
    "<li><a href='/a2'>Opinion: why standards bodies move slowly</a></li>"
    "<li><a href='/a3'>Interview: modernizing legacy payment rails</a></li>"
    "<li><a href='/a4'>Quiz: how well do you know computing history?</a></li>"
    "</ul><div class='ad'>ADVERTISEMENT — Upgrade your cloud bill visibility "
    "with SpendScope. Real-time dashboards, anomaly alerts, forecasting. "
    "Start your 30-day free trial today. No credit card required.</div></aside>"
)

_FOOTER = (
    "<footer><p>Subscribe to our newsletter for weekly long-form features. "
    "By using this site you agree to our terms of service, cookie policy, and "
    "privacy policy. All content copyright the publisher; syndication requires "
    "written permission.</p><p>Related sections: archives, corrections, "
    "masthead, careers, advertise with us, RSS feeds, accessibility statement."
    "</p></footer>"
)

_STYLE = (
    "<style>body{font-family:Georgia,serif;margin:0}nav ul{display:flex;gap:1rem;"
    "list-style:none}.sidebar{float:right;width:300px}.ad{border:1px solid #ccc;"
    "padding:8px;margin-top:12px}article p{line-height:1.6}footer{color:#666;"
    "font-size:.85rem;margin-top:2rem}</style>"
)


def _as_html(page: Page) -> str:
    paragraphs = "".join(
        f"<p>{p.strip()}</p>" for p in page.clean_text.split("\n\n") if p.strip()
    )
    comments = (
        "<section class='comments'><h3>Reader comments (14)</h3>"
        "<p>Sign in to join the discussion. Comments are moderated and may take "
        "time to appear. Please keep the conversation respectful and on topic. "
        "Repeated violations of the community guidelines may result in a ban.</p>"
        "</section>"
    )
    return (
        f"<!doctype html><html><head><title>{page.title}</title>{_STYLE}"
        f"<meta name='description' content='{page.title}'></head>"
        f"<body>{_NAV}{_SIDEBAR}<article><h1>{page.title}</h1>{paragraphs}</article>"
        f"{comments}{_FOOTER}</body></html>"
    )


def _dedent(s: str) -> str:
    return textwrap.dedent(s).strip()


# ---------------------------------------------------------------------------
# The Y2K pages (three pages a search loop would visit hop by hop)
# ---------------------------------------------------------------------------

_Y2K_OVERVIEW = _dedent(
    """
    The Year 2000 problem, widely known as Y2K or the millennium bug, was a
    class of computer defects rooted in how dates were stored. For decades,
    programmers saved memory by recording years with two digits, so 1975 was
    stored as 75 and 1999 as 99. Any arithmetic that crossed the century
    boundary could then go wrong: the year 2000 would be read as 00, which
    naive comparisons treated as 1900. Interest calculations, expiry checks,
    scheduling systems, and sorting routines all depended on those
    comparisons behaving sensibly.

    The two-digit convention was not carelessness. In the 1960s and 1970s,
    memory and storage were extraordinarily expensive, and shaving two bytes
    from every date field across millions of records was a rational saving.
    Few engineers expected the systems they wrote to survive thirty years,
    yet much of that software was still running critical infrastructure in
    the late 1990s — in banks, insurers, utilities, airlines, and government
    agencies.

    A second, less famous defect travelled with it: the leap-year rule.
    Years divisible by 100 are not leap years unless also divisible by 400,
    so 2000 was a leap year while 1900 was not. Code that implemented only
    the first half of the rule rejected 29 February 2000 as an invalid date.

    Concern escalated through the 1990s from a niche maintenance topic to a
    board-level and government-level program. Estimates of worldwide
    remediation spending generally land in the range of 300 to 600 billion
    US dollars. The work itself was unglamorous: inventory every system,
    locate every date field, expand it or window it, test, and redeploy —
    repeated across billions of lines of COBOL, PL/I, C, and assembler.
    """
)

_Y2K_REMEDIATION = _dedent(
    """
    Remediation teams converged on a small set of repair techniques. Field
    expansion rewrote storage so years carried four digits end to end; it
    was the cleanest fix and the most expensive, because files, databases,
    screens, and reports all had to change together. Windowing was the
    pragmatic alternative: leave the two-digit field alone and interpret
    values through a pivot, so for example 00 through 29 meant 2000 to 2029
    while 30 through 99 meant 1930 to 1999. Windowing deferred the problem
    rather than solving it, which is why pivot-related defects still surface
    decades later.

    Testing consumed the majority of budgets. Organizations built parallel
    environments with system clocks rolled forward, replayed production
    workloads against 31 December 1999, 29 February 2000, and other risk
    dates, and certified suppliers with questionnaires and audits. Embedded
    systems were the hardest inventory problem: date logic was burned into
    firmware in process controllers, medical devices, elevators, and power
    plant instrumentation, where nobody could grep the source.

    Coordination happened at unusual scale. National programs published
    readiness assessments by sector, regulators compelled banks and
    utilities to attest to their progress, and the United States and Russia
    even staffed a joint center to avoid misreading early-warning systems
    during the rollover. Insurance markets wrote Y2K exclusions into
    policies, and litigation over who should pay for remediation began years
    before the date arrived.
    """
)

_Y2K_AFTERMATH = _dedent(
    """
    The rollover itself passed with scattered, mostly minor incidents. A
    handful of satellite ground systems, ticketing machines, and government
    websites misbehaved; some credit-card terminals rejected transactions;
    a few date displays read 1900 or 19100. Nothing resembling the feared
    cascading failures of power grids, air traffic, or payments occurred.

    That quiet outcome fed a lasting argument. One reading says the threat
    was overstated — countries and small firms that spent little fared about
    as well as heavy spenders. The opposing reading says the calm was the
    receipt for the work: the systems that mattered most were exactly the
    ones remediated hardest, and post-mortems documented thousands of
    defects found and fixed before they could fire. Most practitioners who
    ran the programs hold the second view, while acknowledging real waste
    at the margins.

    Y2K left durable lessons that outlasted the bug itself: organizations
    discovered they did not know what software they ran until forced to
    inventory it; configuration management and dependency mapping matured;
    and the episode became the standard case study for preventive
    maintenance being invisible when it succeeds. Echoes continue — the
    2038 problem, when 32-bit Unix timestamps overflow, is the same class
    of defect awaiting the same class of program.
    """
)

PAGES: dict[str, Page] = {
    p.url: p
    for p in [
        Page(
            url="https://web.example/history/y2k-overview",
            title="What was the Y2K bug? The millennium problem explained",
            clean_text=_Y2K_OVERVIEW,
        ),
        Page(
            url="https://web.example/tech/y2k-remediation",
            title="Inside the Y2K remediation effort: expansion, windowing, testing",
            clean_text=_Y2K_REMEDIATION,
        ),
        Page(
            url="https://web.example/history/y2k-aftermath",
            title="After the rollover: what actually happened on 1 January 2000",
            clean_text=_Y2K_AFTERMATH,
        ),
    ]
}

for _p in PAGES.values():
    _p.html = _as_html(_p)


# ---------------------------------------------------------------------------
# People + news records (synthetic) for the lookup and cross-record examples
# ---------------------------------------------------------------------------


@dataclass
class Role:
    title: str
    org: str
    start: str  # ISO date
    end: str | None = None


@dataclass
class PersonRecord:
    name: str
    headline: str
    location: str
    roles: list[Role]
    education: list[str]
    websites: list[str]

    def full_text(self) -> str:
        lines = [f"{self.name} — {self.headline} ({self.location})", "Roles:"]
        for r in self.roles:
            lines.append(
                f"  - {r.title}, {r.org}: {r.start} to {r.end or 'present'}"
            )
        lines.append("Education: " + "; ".join(self.education))
        lines.append("Websites: " + ", ".join(self.websites))
        return "\n".join(lines)


@dataclass
class NewsRecord:
    date: str  # ISO date
    org: str
    title: str
    text: str


PEOPLE: list[PersonRecord] = [
    PersonRecord(
        name="Dana Whitfield",
        headline="VP of Data Platforms",
        location="Denver, US",
        roles=[
            Role("VP of Data Platforms", "Nortemira Logistics", "2026-05-04"),
            Role("Director of Data Engineering", "Halvern Retail Group", "2022-02-01", "2026-04-30"),
            Role("Senior Data Engineer", "Halvern Retail Group", "2019-06-01", "2022-01-31"),
        ],
        education=["MS Computer Science, CU Boulder"],
        websites=["https://web.example/people/dana-whitfield"],
    ),
    PersonRecord(
        name="Priya Raghunathan",
        headline="Head of Applied AI",
        location="London, UK",
        roles=[
            Role("Head of Applied AI", "Coralbank Financial", "2026-06-15"),
            Role("Principal ML Engineer", "Coralbank Financial", "2023-09-01", "2026-06-14"),
        ],
        education=["PhD Machine Learning, University of Edinburgh"],
        websites=["https://web.example/people/priya-raghunathan"],
    ),
    PersonRecord(
        name="Marcus Oyelaran",
        headline="Chief Technology Officer",
        location="Austin, US",
        roles=[
            Role("Chief Technology Officer", "Brightgate Health", "2021-03-01"),
        ],
        education=["BS Electrical Engineering, UT Austin"],
        websites=["https://web.example/people/marcus-oyelaran"],
    ),
    PersonRecord(
        name="Elena Voss",
        headline="Director of Machine Learning",
        location="Berlin, DE",
        roles=[
            Role("Director of Machine Learning", "Tessellate Mobility", "2026-04-20"),
            Role("ML Team Lead", "Arving Systems", "2021-01-10", "2026-04-01"),
        ],
        education=["MSc Informatics, TU Munich"],
        websites=["https://web.example/people/elena-voss"],
    ),
    PersonRecord(
        name="Tomas Lindqvist",
        headline="VP Engineering",
        location="Stockholm, SE",
        roles=[
            Role("VP Engineering", "Fjordline Energy", "2024-11-01"),
        ],
        education=["MSc Engineering Physics, KTH"],
        websites=["https://web.example/people/tomas-lindqvist"],
    ),
]

NEWS: list[NewsRecord] = [
    NewsRecord(
        date="2026-05-06",
        org="Nortemira Logistics",
        title="Nortemira Logistics announces data platform leadership hire",
        text=(
            "Nortemira Logistics said it has appointed Dana Whitfield as VP of "
            "Data Platforms, a newly created role, as the freight operator "
            "consolidates its warehouse telemetry and routing data ahead of a "
            "planned real-time pricing rollout in Q3."
        ),
    ),
    NewsRecord(
        date="2026-06-17",
        org="Coralbank Financial",
        title="Coralbank forms applied AI group under new head",
        text=(
            "Coralbank Financial has promoted Priya Raghunathan to Head of "
            "Applied AI, standing up a group tasked with moving fraud and "
            "onboarding models from pilots into production across its retail "
            "banking arm."
        ),
    ),
    NewsRecord(
        date="2026-04-22",
        org="Tessellate Mobility",
        title="Tessellate Mobility hires ML director from Arving Systems",
        text=(
            "Tessellate Mobility announced Elena Voss will join as Director of "
            "Machine Learning, reporting to the CTO, to lead its demand "
            "forecasting and fleet rebalancing modeling effort."
        ),
    ),
    NewsRecord(
        date="2026-02-12",
        org="Brightgate Health",
        title="Brightgate Health expands Austin engineering hub",
        text=(
            "Brightgate Health is adding 120 seats to its Austin campus, with "
            "hiring focused on platform reliability and clinical integrations, "
            "the company said."
        ),
    ),
]


# ---------------------------------------------------------------------------
# Retrieval surfaces
# ---------------------------------------------------------------------------


def _match_score(query: str, text: str) -> int:
    text_l = text.lower()
    return sum(1 for w in set(query.lower().split()) if w in text_l)


def serp_search(query: str, k: int = 3) -> list[SerpResult]:
    """SERP-shaped search: links plus ~30-word snippets, nothing more."""
    ranked = sorted(
        PAGES.values(), key=lambda p: _match_score(query, p.title + p.clean_text), reverse=True
    )
    out = []
    for page in ranked[:k]:
        words = page.clean_text.split()
        out.append(SerpResult(title=page.title, url=page.url, snippet=" ".join(words[:30]) + " …"))
    return out


def fetch(url: str) -> str:
    """Fetch one page: returns raw HTML, boilerplate and all."""
    page = PAGES.get(url)
    if page is None:
        raise KeyError(f"unknown url: {url}")
    return page.html


def neural_search(query: str, k: int = 3) -> list[str]:
    """Semantic-search-shaped result: relevant *fragments*, not full records."""
    scored = sorted(PEOPLE, key=lambda r: _match_score(query, r.full_text()), reverse=True)
    frags = []
    for rec in scored[:k]:
        first_role = rec.roles[0]
        frags.append(
            f"…{rec.name} … {first_role.title} at {first_role.org} … {rec.location}…"
        )
    return frags


def owned_index_search(query: str, scope: str = "wiki") -> CleanDocument:
    """Owned-index-shaped search: one call returns a finished document.

    The index did the crawling/cleaning ahead of time, so the answer to a
    topic query is the merged clean text of every page on that topic.
    """
    if scope == "people":
        best = max(PEOPLE, key=lambda r: _match_score(query, r.full_text()))
        return CleanDocument(
            title=f"Profile: {best.name}",
            text=best.full_text(),
            source_urls=best.websites,
        )
    if scope == "news":
        hits = [n for n in NEWS if _match_score(query, n.org + " " + n.title + " " + n.text) > 0]
        body = "\n\n".join(f"[{n.date}] {n.title}\n{n.text}" for n in hits) or "No coverage found."
        return CleanDocument(title=f"News: {query}", text=body)
    # topic/wiki scope: merged clean article across the crawled pages
    ranked = sorted(
        PAGES.values(), key=lambda p: _match_score(query, p.title + p.clean_text), reverse=True
    )
    merged = "\n\n".join(f"## {p.title}\n\n{p.clean_text}" for p in ranked)
    return CleanDocument(
        title=f"Topic report: {query}",
        text=merged,
        source_urls=[p.url for p in ranked],
    )


def news_in_window(start: str, end: str) -> list[NewsRecord]:
    """Date-windowed news scope."""
    return [n for n in NEWS if start <= n.date <= end]


def people_with_new_role(titles_like: list[str], start: str, end: str) -> list[tuple[PersonRecord, Role]]:
    """People scope query: who started a matching role inside the window."""
    hits = []
    for rec in PEOPLE:
        for role in rec.roles:
            if role.end is None and start <= role.start <= end:
                if any(t.lower() in role.title.lower() for t in titles_like):
                    hits.append((rec, role))
    return hits
