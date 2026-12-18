"""Hugging Face Daily Papers API 어댑터.

하는 일
1. API(limit=50)에서 최근 hours시간에 소개된, 추천 min_upvotes개 이상인 논문을 RawArticle로 바꾼다.
2. 필요한 칸만 꺼내고 형이 맞지 않는 글은 버린다. 주소는 논문 번호로 만든다.
3. 원문 페이지는 가져오지 않는다.

근거: docs/01-prd.md 5절 ① · docs/04-security.md 3 · D-0004

이력
2026-12-18  eple  처음 작성 — 참고 노트북의 from_hf_papers 이식
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from newsletter.domain.models import RawArticle
from newsletter.sources.base import HttpGet

_ID = re.compile(r"^[\w.\-]{1,40}$")


class HfPapersSource:
    name = "HF Papers"

    def __init__(self, get: HttpGet, limit: int = 50, min_upvotes: int = 10) -> None:
        self._get = get
        self._limit = limit
        self._min_upvotes = min_upvotes

    def fetch(self, hours: int) -> list[RawArticle]:
        r = self._get("https://huggingface.co/api/daily_papers", params={"limit": self._limit})
        r.raise_for_status()
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        items: list[RawArticle] = []
        for x in r.json():
            try:
                p = x["paper"]
                pid, title, summary = p["id"], p["title"], p.get("summary", "")
                upvotes = p.get("upvotes", 0)
                at = datetime.fromisoformat(p["submittedOnDailyAt"].replace("Z", "+00:00"))
            except (KeyError, TypeError, ValueError, AttributeError):
                continue  # 형이 맞지 않는 글은 버린다
            if not (isinstance(pid, str) and _ID.match(pid) and isinstance(title, str)
                    and isinstance(summary, str) and isinstance(upvotes, int)):
                continue
            if at.tzinfo is None:
                at = at.replace(tzinfo=timezone.utc)
            if at < cutoff or upvotes < self._min_upvotes:
                continue
            items.append(RawArticle(title=title, url=f"https://huggingface.co/papers/{pid}",
                                    source=self.name, at=at, html=summary))
        return items
