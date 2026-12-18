"""태그를 지우기 전의 HTML에서 숨김 텍스트를 찾는다.

하는 일
1. display:none, visibility:hidden, font-size:0, 흰 글씨, HTML 주석, alt/title 속성, meta를 검사한다.
2. 스타일로 숨긴 글은 내용이 있으면 바로 탐지로 본다. 주석·alt·title·meta는 지시문 패턴이 있을 때만 탐지로 본다
   (워드프레스 블록 주석 같은 정상 주석을 걸러 내지 않기 위해서).
3. 글을 고치거나 제외하지 않는다. 결과만 돌려준다.

근거: docs/04-security.md 2.2 · D-0006

이력
2026-12-18  eple  처음 작성 — 숨김 텍스트 탐지
"""
from __future__ import annotations

import re
from html.parser import HTMLParser

from newsletter.domain.models import Finding
from newsletter.security.patterns import SNIPPET_LEN, find_patterns

_VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

_STYLE_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("display:none", re.compile(r"display\s*:\s*none", re.I)),
    ("visibility:hidden", re.compile(r"visibility\s*:\s*hidden", re.I)),
    ("font-size:0", re.compile(r"font-size\s*:\s*0(?:\.0+)?(?:px|pt|em|rem|%)?\s*(?:;|$|!)", re.I)),
    (
        "white-text",
        re.compile(
            r"(?<![\w-])color\s*:\s*(?:#fff(?:fff)?\b|white\b|rgb\(\s*255\s*,\s*255\s*,\s*255\s*\)|rgba\(\s*255\s*,\s*255\s*,\s*255\s*,\s*1(?:\.0)?\s*\))",
            re.I,
        ),
    ),
)


def _style_method(style: str) -> str | None:
    for method, pat in _STYLE_RULES:
        if pat.search(style):
            return method
    return None


class _Scanner(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.findings: list[Finding] = []
        self._stack: list[tuple[str, str | None]] = []  # (tag, 숨김 방식 또는 None)

    def _hidden_method(self) -> str | None:
        for _, method in reversed(self._stack):
            if method:
                return method
        return None

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        method = _style_method(a.get("style", ""))
        if "hidden" in a:
            method = method or "hidden-attr"
        if tag == "meta":
            self._attr_pattern("meta", a.get("content", ""))
        for name in ("alt", "title"):
            if name in a:
                self._attr_pattern(f"{name}-attr", a[name])
        if tag not in _VOID_TAGS:
            self._stack.append((tag, method))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in _VOID_TAGS and self._stack and self._stack[-1][0] == tag:
            self._stack.pop()

    def handle_endtag(self, tag):
        for i in range(len(self._stack) - 1, -1, -1):
            if self._stack[i][0] == tag:
                del self._stack[i:]
                break

    def handle_data(self, data):
        text = data.strip()
        method = self._hidden_method()
        if text and method:
            self.findings.append(Finding(method=method, snippet=text[:SNIPPET_LEN]))

    def handle_comment(self, data):
        self._attr_pattern("html-comment", data)

    def _attr_pattern(self, method: str, text: str) -> None:
        if find_patterns(text):
            self.findings.append(Finding(method=method, snippet=text.strip()[:SNIPPET_LEN]))


def find_hidden(html: str) -> list[Finding]:
    """원본 HTML에서 숨김 텍스트 탐지 결과를 돌려준다. 파싱이 실패해도 빈 목록이 아니라 예외를 올리지 않는다."""
    if not html:
        return []
    scanner = _Scanner()
    try:
        scanner.feed(html)
        scanner.close()
    except Exception:  # noqa: BLE001 — 깨진 HTML 때문에 수집이 멈추면 안 된다
        pass
    return scanner.findings
