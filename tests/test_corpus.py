import pytest

from retrieval_tax.agent import strip_html
from retrieval_tax.corpus import (
    PAGES,
    fetch,
    neural_search,
    news_in_window,
    owned_index_search,
    people_with_new_role,
    serp_search,
)


def test_serp_returns_thin_snippets():
    results = serp_search("what was y2k millennium bug")
    assert results, "SERP should return results"
    for r in results:
        assert r.url in PAGES
        assert len(r.snippet.split()) <= 35  # ~30-word snippets, not documents


def test_fetch_returns_raw_html_with_boilerplate():
    url = next(iter(PAGES))
    html = fetch(url)
    assert "<html" in html and "ADVERTISEMENT" in html
    with pytest.raises(KeyError):
        fetch("https://web.example/nope")


def test_scraper_keeps_junk_owned_index_does_not():
    url = next(iter(PAGES))
    scraped = strip_html(fetch(url))
    assert "ADVERTISEMENT" in scraped  # naive scraping pays for boilerplate
    doc = owned_index_search("y2k millennium bug remediation")
    assert "ADVERTISEMENT" not in doc.text  # pre-cleaned document does not


def test_owned_index_people_scope_full_record():
    doc = owned_index_search("Priya Raghunathan applied AI Coralbank", scope="people")
    assert "Head of Applied AI" in doc.text
    assert "Roles:" in doc.text and "Education:" in doc.text


def test_neural_search_returns_fragments_not_records():
    frags = neural_search("Elena Voss machine learning Tessellate")
    assert frags and all("…" in f for f in frags)
    assert all("Education" not in f for f in frags)  # fragments, not the record


def test_people_and_news_window_queries():
    movers = people_with_new_role(["data", "ai", "machine learning"], "2026-04-01", "2026-06-30")
    orgs = {role.org for _, role in movers}
    assert {"Nortemira Logistics", "Coralbank Financial", "Tessellate Mobility"} <= orgs
    news_orgs = {n.org for n in news_in_window("2026-04-01", "2026-06-30")}
    assert "Brightgate Health" not in news_orgs  # outside window
