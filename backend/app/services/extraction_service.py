"""Cleans raw HTML/visible text into compact, LLM-ready Markdown-ish text.

Fallback order:
  1. Trafilatura article extraction (best for articles/docs)
  2. Semantic HTML (<article>/<main>) via BeautifulSoup
  3. Playwright's raw visible body text (last resort)
"""
import re

import trafilatura
from bs4 import BeautifulSoup

from app.core.config import get_settings

_WHITESPACE_RE = re.compile(r"[ \t]+")
_BLANK_LINES_RE = re.compile(r"\n{3,}")

_NOISE_PATTERNS = [
    re.compile(r"^\s*(accept cookies|we use cookies|cookie policy)\s*$", re.I),
    re.compile(r"^\s*(sign in|log in|subscribe|newsletter)\s*$", re.I),
    re.compile(r"^\s*©.*(all rights reserved)?\s*$", re.I),
]


class ExtractionService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def clean(self, html: str, visible_text: str) -> str:
        content = self._extract_article(html) or self._extract_semantic_html(html) or visible_text
        content = self._strip_noise(content)
        return self._truncate(content)

    @staticmethod
    def _extract_article(html: str) -> str | None:
        try:
            extracted = trafilatura.extract(html, include_comments=False, include_tables=True)
            return extracted.strip() if extracted else None
        except Exception:
            return None

    @staticmethod
    def _extract_semantic_html(html: str) -> str | None:
        try:
            soup = BeautifulSoup(html, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                tag.decompose()
            main = soup.find("article") or soup.find("main") or soup.find("section")
            if main:
                text = main.get_text(separator="\n")
                return text.strip() or None
            return None
        except Exception:
            return None

    def _strip_noise(self, text: str) -> str:
        lines = text.splitlines()
        cleaned_lines = []
        seen = set()
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            if any(p.match(stripped) for p in _NOISE_PATTERNS):
                continue
            if len(stripped) < 3:
                continue
            # Drop exact-duplicate short lines (typical of repeated nav/footer items)
            key = stripped.lower()
            if len(stripped) < 60 and key in seen:
                continue
            seen.add(key)
            cleaned_lines.append(stripped)

        result = "\n".join(cleaned_lines)
        result = _WHITESPACE_RE.sub(" ", result)
        result = _BLANK_LINES_RE.sub("\n\n", result)
        return result.strip()

    def _truncate(self, text: str) -> str:
        limit = self.settings.max_content_chars
        if len(text) <= limit:
            return text
        return text[:limit].rsplit(" ", 1)[0] + "\n\n[...content truncated...]"
