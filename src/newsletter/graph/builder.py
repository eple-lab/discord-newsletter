"""StateGraph를 조립한다: 노드에 의존성을 넣고, 조건 분기와 Send를 정한다.

하는 일
1. Dependencies(소스·LLM·발행기·보안 로그·설정)로 다섯 노드를 만들어 그래프에 잇는다.
2. select 뒤에서 기사마다 report를 Send로 동시에 띄우고, 고른 기사가 0건이면 publish로 바로 간다.
3. 노드마다 소요 시간을 첫 로그 줄에 붙인다. 노드의 업무 로직은 두지 않는다.

근거: docs/02-enterprise-architecture.md 2.2, 2.5 · D-0001, D-0002

이력
2026-12-18  eple  처음 작성 — 그래프 조립
"""
from __future__ import annotations

import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

from newsletter.config.settings import NewsletterConfig
from newsletter.domain.state import BriefState
from newsletter.llm.base import LLMClient
from newsletter.nodes.collect import make_collect
from newsletter.nodes.publish import make_publish
from newsletter.nodes.report import ReportIn, make_report
from newsletter.nodes.select import make_select
from newsletter.nodes.verify import make_verify
from newsletter.publishers.base import Publisher
from newsletter.security.audit_log import AuditLog
from newsletter.sources.base import Source


@dataclass
class Dependencies:
    sources: Sequence[Source]
    llm: LLMClient
    publisher: Publisher
    audit: AuditLog
    config: NewsletterConfig


def _timed(fn: Callable[[BriefState], dict]) -> Callable[[BriefState], dict]:
    """첫 로그 줄 끝에 소요 시간을 붙인다."""

    def wrapped(state: BriefState) -> dict:
        t0 = time.perf_counter()
        out = fn(state)
        if out.get("log"):
            out["log"][0] += f" · {time.perf_counter() - t0:.1f}초"
        return out

    return wrapped


def fan_report(state: BriefState):
    """select 뒤에서 어디로 갈지 정한다. 고른 기사가 없으면 바로 publish."""
    if not state["picked"]:
        return "publish"
    return [Send("report", {"item": it, "rank": i}) for i, it in enumerate(state["picked"])]


def build_graph(deps: Dependencies):
    cfg = deps.config
    g = StateGraph(BriefState)
    g.add_node("collect", _timed(make_collect(deps.sources, deps.audit)))
    g.add_node("select", _timed(make_select(deps.llm, cfg.criteria, cfg.batch, cfg.pass_n, cfg.target)))
    g.add_node("report", make_report(deps.llm, cfg.min_summary), input_schema=ReportIn)
    g.add_node("verify", _timed(make_verify(deps.llm)))
    g.add_node("publish", _timed(make_publish(deps.publisher, deps.llm.provider, deps.llm.model)))
    g.add_edge(START, "collect")
    g.add_edge("collect", "select")
    g.add_conditional_edges("select", fan_report, ["report", "publish"])
    g.add_edge("report", "verify")
    g.add_edge("verify", "publish")
    g.add_edge("publish", END)
    return g.compile()
