"""LLMClient 포트, 공통 오류, 스키마 재시도 도우미.

하는 일
1. LLMClient Protocol(provider, model, structured(system, user, schema))과 LLMError를 정의한다.
2. retry_once_on_invalid: 응답이 스키마와 안 맞으면 한 번만 다시 요청하고, 그래도 안 되면 LLMError를 올린다.
3. describe_error: 오류에서 종류와 상태 코드만 뽑는다(키·주소·본문은 메시지에 넣지 않는다).
4. SDK는 가져오지 않는다.

근거: docs/03-llm-providers.md 2 · D-0003

이력
2026-12-18  eple  처음 작성 — LLM 포트
"""
from __future__ import annotations

import json
from collections.abc import Callable
from typing import Protocol, TypeVar

from pydantic import BaseModel, ValidationError

T = TypeVar("T", bound=BaseModel)


class LLMError(Exception):
    """LLM 호출이 실패했을 때."""


class LLMClient(Protocol):
    provider: str
    model: str

    def structured(self, system: str, user: str, schema: type[T]) -> T: ...


def describe_error(e: BaseException) -> str:
    """오류 종류와 상태 코드만 문자열로 돌려준다."""
    code = getattr(e, "status_code", None)
    return f"{type(e).__name__}" + (f" (상태 코드 {code})" if code else "")


def retry_once_on_invalid(attempt: Callable[[], T]) -> T:
    """attempt()가 스키마 오류를 내면 한 번만 다시 부른다. 호출 자체의 오류는 그대로 LLMError로 올린다."""
    last: Exception | None = None
    for _ in range(2):
        try:
            return attempt()
        except (ValidationError, json.JSONDecodeError, ValueError) as e:
            last = e
    raise LLMError(f"응답이 스키마와 맞지 않습니다 ({type(last).__name__})")
