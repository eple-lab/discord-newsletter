"""한글 비율 검사.

하는 일
1. 글자(문자) 중 한글 음절이 차지하는 비율을 계산한다.
2. 기본 기준 0.3 이상이면 한국어로 본다. 글자가 하나도 없으면 한국어가 아닌 것으로 본다.
3. 재요청 여부는 정하지 않는다(report 노드가 한다).

근거: docs/01-prd.md F-07 · D-0006

이력
2026-12-18  eple  처음 작성 — 한글 비율
"""
from __future__ import annotations

HANGUL_THRESHOLD = 0.3


def hangul_ratio(text: str) -> float:
    """글자 중 한글 음절의 비율(0~1). 글자가 없으면 0."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    hangul = sum(1 for c in letters if "\uac00" <= c <= "\ud7a3")
    return hangul / len(letters)


def is_korean(text: str, threshold: float = HANGUL_THRESHOLD) -> bool:
    return hangul_ratio(text) >= threshold
