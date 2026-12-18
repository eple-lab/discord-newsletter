"""⑤ 발행 노드: 검수를 통과한 브리핑을 발행기에 넘긴다.

하는 일
1. verified와 실행 정보(프로바이더·모델·보안 경고 수와 내용)를 Publisher에 넘긴다. 기사가 0건이어도 넘긴다(빈 날 카드).
2. 로그에 건수와 보냄/dry-run을 남기고, 보안 경고가 있으면 요약 줄을 남긴다.
3. 실제 전송 방식과 DRY_RUN 판단은 발행기가 한다. 전송 실패는 PublishError로 그대로 올린다.

근거: docs/01-prd.md 5절 ⑤ · D-0010

이력
2026-12-18  eple  처음 작성 — 발행 노드
2026-12-18  eple  보안 경고 내용을 RunInfo로 넘김 (D-0006 보완)
"""
from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta, timezone

from newsletter.domain.models import RunInfo
from newsletter.domain.state import BriefState
from newsletter.publishers.base import Publisher

KST = timezone(timedelta(hours=9))


def make_publish(publisher: Publisher, provider: str, model: str,
                 now: Callable[[], datetime] = lambda: datetime.now(timezone.utc)):
    def publish(state: BriefState) -> dict:
        verified = state["verified"]
        events = state["security_events"]
        warnings = len(events)
        details = [f"[{ev.get('source', '')}] {ev.get('method', '')} · {ev.get('snippet', '')}" for ev in events]
        info = RunInfo(provider=provider, model=model, security_warnings=warnings, security_details=details)
        sent = publisher.publish(now().astimezone(KST).strftime("%Y-%m-%d"), verified, info)
        count = f"{len(verified)}건" if verified else "새 소식 없음"
        log = [f"⑤ 발행   {count} · {'보냄' if sent else 'dry-run'}"]
        if warnings:
            log.append(f"   보안 경고 {warnings}건이 있었습니다 (logs/security-*.jsonl 확인)")
        return {"log": log}

    return publish
