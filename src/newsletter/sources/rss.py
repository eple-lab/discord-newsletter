"""RSS 피드 어댑터. 최근 글을 RawArticle로 돌려준다.

하는 일
1. 피드를 내려받아 feedparser로 읽고, 최근 hours시간 안의 글만 RawArticle로 만든다.
2. 소개 글은 content 칸이 있으면 그것, 없으면 summary 칸(intro_html/intro_text). 시간대 없는 날짜는 KST로 읽는다.
3. 날짜 없는 글은 버린다. 태그 제거(저장용 summary 만들기)는 하지 않고 원본 html을 넘긴다.

근거: docs/01-prd.md 5절 ① · D-0004

이력
2026-12-18  eple  처음 작성 — 참고 노트북의 RSS 수집 이식
"""
from __future__ import annotations

import html as htmllib
import re
from datetime import datetime, timedelta, timezone

import feedparser

from newsletter.domain.models import RawArticle
from newsletter.sources.base import HttpGet

KST = timezone(timedelta(hours=9))
_TAG = re.compile(r"<[^>]+>")
_ZONE = re.compile(r"(Z|[A-Z]{3}|[+-]\d{2}:?\d{2})$")


def strip_tags(s: str | None) -> str:
    """HTML 태그를 지우고 글자만 남긴다. 엔티티는 풀고, 풀려서 생긴 태그도 한 번 더 지운다."""
    once = _TAG.sub("", s or "")
    return _TAG.sub("", htmllib.unescape(once)).strip()


def published_at(entry) -> datetime | None:
    """글이 올라온 시각(UTC aware). 날짜가 없으면 None. 시간대 표기 없는 날짜는 KST로 읽는다."""
    t = entry.get("published_parsed")
    if not t:
        return None
    has_zone = _ZONE.search(entry.get("published", "").strip())
    return datetime(*t[:6], tzinfo=timezone.utc if has_zone else KST).astimezone(timezone.utc)


def intro_html(entry) -> str:
    """소개 글의 원본(HTML). content 칸에 글이 있으면 그것, 없으면 summary 칸."""
    contents = entry.get("content")
    content = contents[0].get("value", "") if contents else ""
    return content if strip_tags(content) else (entry.get("summary", "") or "")


def intro_text(entry) -> str:
    """RSS 글 한 건의 소개 글(태그 제거). content → summary 순."""
    return strip_tags(intro_html(entry))


class RssSource:
    def __init__(self, name: str, url: str, get: HttpGet) -> None:
        self.name = name
        self._url = url
        self._get = get

    def fetch(self, hours: int) -> list[RawArticle]:
        r = self._get(self._url)
        r.raise_for_status()
        feed = feedparser.parse(r.content)
        if feed.bozo and not feed.entries:
            raise ValueError("피드를 읽을 수 없습니다")
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        items: list[RawArticle] = []
        for e in feed.entries:
            at = published_at(e)
            if not at or at < cutoff:
                continue
            title, link = e.get("title"), e.get("link")
            if not title or not link:
                continue
            items.append(RawArticle(title=title, url=link, source=self.name, at=at, html=intro_html(e)))
        return items
