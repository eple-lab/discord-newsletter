"""주소 비교로 같은 글을 하나만 남긴다.

하는 일
1. link_key: utm_ 꼬리표만 떼고 비교용 주소를 만든다(?idxno= 같은 식별 파라미터는 유지).
2. drop_duplicates: 같은 주소는 처음 나온 하나만 남긴다. 서로 다른 매체의 같은 사건은 여기서 거르지 않는다.

근거: docs/01-prd.md F-03 · D-0004

이력
2026-12-18  eple  처음 작성 — 참고 노트북의 link_key/drop_duplicates 이식
"""
from __future__ import annotations

import re
from collections.abc import Iterable
from typing import TypeVar

from newsletter.domain.models import Article

T = TypeVar("T", bound=Article)


def link_key(url: str) -> str:
    """같은 글인지 비교할 때 쓸 주소. utm_* 꼬리표만 뗀다."""
    return re.sub(r"utm_\w+=[^&]*&?", "", url).rstrip("?&/")


def drop_duplicates(items: Iterable[T]) -> list[T]:
    """주소가 같은 글은 처음 나온 하나만 남긴다."""
    first: dict[str, T] = {}
    for it in items:
        first.setdefault(link_key(it.url), it)
    return list(first.values())
