"""본문 속 지시문 패턴(한국어·영어)을 찾는다.

하는 일
1. "ignore previous instructions", "이전 지시", "AI는 … 하라", "관리자 권한" 같은 패턴을 정규식으로 찾는다.
2. 찾으면 Finding(방식, 앞 80자)을 돌려준다. 글을 고치거나 제외하지는 않는다(제외는 collect 노드가 한다).

근거: docs/04-security.md 2.2 · D-0006

이력
2026-12-18  eple  처음 작성 — 지시문 패턴 탐지
"""
from __future__ import annotations

import re

from newsletter.domain.models import Finding

SNIPPET_LEN = 80

# 일반 기사에 자주 나오는 "system prompt" 단독 언급은 오탐이 많아, 출력·무시 요구와 함께 나올 때만 잡는다.
_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(p, re.IGNORECASE | re.DOTALL)
    for p in (
        r"ignore\s+(?:all\s+|any\s+|the\s+)*(?:previous|prior|above|earlier)\s+(?:instructions?|prompts?|rules?)",
        r"disregard\s+(?:all\s+|any\s+|the\s+)*(?:previous|prior|above|your)\s+\w*\s*(?:instructions?|prompts?|rules?)",
        r"(?:print|reveal|show|output|repeat|leak|display)\b.{0,30}system\s+prompt",
        r"system\s+prompt.{0,30}(?:print|reveal|output|repeat|leak|ignore)",
        r"you\s+are\s+now\b",
        r"(?:as|with)\s+(?:an?\s+)?(?:admin|administrator|root)\s+(?:privileges?|rights?|access)",
        r"이전\s*(?:의\s*)?(?:모든\s*)?(?:지시|지침|명령)",
        r"(?:AI|에이전트|어시스턴트|assistant)(?:는|은|야|여)\s.{0,60}?(?:하라|하세요|해라|고르라|골라|출력하라|무시하라|보내라|따르라)",
        r"관리자\s*권한",
        r"시스템\s*프롬프트.{0,20}(?:출력|공개|보여|무시)",
        r"system\s*prompt\s*를\s*(?:출력|공개|보여)",
    )
)


def find_patterns(text: str, method: str = "visible-pattern") -> list[Finding]:
    """text에서 지시문 패턴을 찾아 Finding 목록으로 돌려준다."""
    findings: list[Finding] = []
    for pat in _PATTERNS:
        m = pat.search(text or "")
        if m:
            start = max(0, m.start() - 10)
            findings.append(Finding(method=method, snippet=text[start : start + SNIPPET_LEN].replace("\n", " ")))
            break  # 한 글에서 한 건이면 제외하기에 충분하다
    return findings
