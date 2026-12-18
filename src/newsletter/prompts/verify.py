"""검수 단계의 프롬프트를 만든다.

하는 일
1. 뜻 대조 판정 기준(CHECKER)과, 받은 요약·브리핑 세 칸을 담은 사용자 프롬프트를 만든다.
2. 받은 요약은 외부 내용이라 <external_content>로 감싼다. LLM은 부르지 않는다.

근거: docs/01-prd.md 5절 ④ · D-0009

이력
2026-12-18  eple  처음 작성 — 검수 프롬프트
"""
from __future__ import annotations

from newsletter.domain.models import Briefing
from newsletter.prompts.guard import wrap_external

CHECKER = (
    "뉴스 브리핑이 받은 요약에서 뒷받침되는지 판정하세요.\n"
    "- 헤드라인과 요약: 받은 요약에 있는 내용만 담아야 합니다.\n"
    "- why: 받은 요약에서 이끌어 낸 해석과 권고는 괜찮습니다. "
    "받은 요약에 없는 숫자, 이름, 날짜, 출시 여부 같은 사실을 새로 주장하면 문제입니다.\n"
    "번역이나 단위 환산은 문제가 아닙니다."
)


def verify_user(b: Briefing) -> str:
    given = wrap_external(b.given, b.source)
    return f"[받은 요약]\n{given}\n\n[헤드라인]\n{b.headline}\n\n[요약]\n{b.summary}\n\n[why]\n{b.why}"
