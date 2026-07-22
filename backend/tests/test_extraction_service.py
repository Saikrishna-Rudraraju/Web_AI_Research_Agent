from app.services.extraction_service import ExtractionService

_REALISTIC_ARTICLE_HTML = """
<html><body>
<nav><a href="/">Home</a> <a href="/about">About</a> <a href="/contact">Contact</a></nav>
<main>
<h1>Understanding Async Python</h1>
<p>Asynchronous programming in Python allows developers to write concurrent
code using the async and await keywords. This pattern is especially useful
for I/O-bound and high-level structured network code.</p>
<p>FastAPI takes full advantage of Python's async capabilities, allowing it
to handle many simultaneous connections efficiently without blocking the
event loop, which is a major advantage for building scalable APIs.</p>
<p>Understanding when to use async versus sync code is an important skill
for backend developers working on modern web frameworks and services.</p>
</main>
<footer>Copyright 2026 Example Site. All rights reserved. Subscribe to our newsletter.</footer>
</body></html>
"""


def test_clean_extracts_main_article_and_strips_nav_footer():
    service = ExtractionService()
    cleaned = service.clean(_REALISTIC_ARTICLE_HTML, "irrelevant fallback text")
    assert "async" in cleaned.lower()
    assert "fastapi" in cleaned.lower()
    assert "home" not in cleaned.lower().split("\n")[0]  # nav not leaked in
    assert "subscribe to our newsletter" not in cleaned.lower()


def test_clean_falls_back_to_visible_text_when_html_is_unusable():
    service = ExtractionService()
    # Malformed / near-empty HTML that trafilatura and BeautifulSoup can't
    # meaningfully parse into an article - should fall back to Playwright's
    # raw visible text.
    html = "<html><body></body></html>"
    visible_text = "This is the only real content available, rendered client-side by JS."
    cleaned = service.clean(html, visible_text)
    assert "only real content available" in cleaned.lower()


def test_strip_noise_removes_cookie_and_signin_boilerplate_lines():
    service = ExtractionService()
    text = "Accept Cookies\nSign in\nThis is the actual useful sentence to keep."
    cleaned = service._strip_noise(text)
    assert "accept cookies" not in cleaned.lower()
    assert "sign in" not in cleaned.lower()
    assert "actual useful sentence" in cleaned.lower()


def test_truncate_respects_max_content_chars():
    service = ExtractionService()
    service.settings.max_content_chars = 50
    long_text = "word " * 100
    result = service._truncate(long_text)
    assert len(result) <= 50 + len("\n\n[...content truncated...]")
    assert "truncated" in result
