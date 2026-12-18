"""선별(예선·본선) 단계의 프롬프트를 만든다.

하는 일
1. 선별 기준(CRITERIA, 설정 파일)과 건수로 시스템 프롬프트를 만든다.
2. 후보 목록을 번호 붙은 글로 만들어 <external_content>로 감싼다. LLM은 부르지 않는다.

근거: docs/01-prd.md 5절 ② · D-0008

이력
2026-12-18  eple  처음 작성 — 선별 프롬프트
"""
from __future__ import annotations

from collections.abc import Sequence

from newsletter.domain.models import Article
from newsletter.prompts.guard import wrap_external


def select_system(criteria: str, n: int) -> str:
    return (
        f"{criteria}\n\n아래 목록을 서로 비교해 중요한 순서대로 {n}건을 고르세요. "
        "같은 사건을 다룬 기사는 하나만 고르세요. "
        "index는 목록 앞의 번호이고, event에는 사건의 짧은 이름을 쓰세요."
    )


def select_user(items: Sequence[Article]) -> str:
    listing = "\n".join(f"{i}. [{it.source}] {it.title}" for i, it in enumerate(items))
    return wrap_external(listing, "candidates")
