"""작성 단계의 프롬프트를 만든다.

하는 일
1. 기자 역할 시스템 프롬프트(WRITER)와, 제목·받은 요약을 감싼 사용자 프롬프트를 만든다.
2. 한국어로 다시 쓰라는 재요청 문구를 제공한다. LLM은 부르지 않는다.

근거: docs/01-prd.md 5절 ③ · D-0009

이력
2026-12-18  eple  처음 작성 — 작성 프롬프트
"""
from __future__ import annotations

from newsletter.prompts.guard import wrap_external

WRITER = (
    "당신은 국내 개발팀을 위한 AI 뉴스레터 기자입니다.\n"
    "아래 기사의 제목과 요약만 읽고 헤드라인, 요약, 왜 중요한지를 쓰세요.\n"
    "요약에 없는 숫자, 이름, 날짜, 사실은 쓰지 마세요.\n"
    "'주목된다', '기대를 모은다' 같은 기자체 표현은 쓰지 마세요.\n"
    "세 칸 모두 한국어로 쓰세요."
)

RETRY_NOTE = "\n\n[재요청] 이전 답에 한글이 거의 없었습니다. 세 칸 모두 반드시 한국어로 다시 쓰세요."


def write_user(title: str, given: str, source: str, retry: bool = False) -> str:
    body = wrap_external(f"[제목]\n{title}\n\n[요약]\n{given}", source)
    return body + (RETRY_NOTE if retry else "")
