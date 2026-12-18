"""선별 노드 단위 테스트 U-06, U-07, U-08.

하는 일
1. 0건이면 LLM을 부르지 않는지, 없는 번호가 버려지는지, 같은 사건이 하나로 줄어드는지 확인한다.
2. 40건 묶음 예선 → 본선 흐름과, 예선 묶음 실패 처리를 확인한다.

근거: docs/05-test-strategy.md 2 (U-06, U-07, U-08) · D-0008

이력
2026-12-18  eple  처음 작성 — 선별 테스트
"""
import pytest

from newsletter.domain.models import Pick, Shortlist
from newsletter.llm.base import LLMError
from newsletter.nodes.select import make_select
from tests.fakes import FakeLLM, article

CRIT = "기준"


def _state(n):
    return {"collected": [article(i) for i in range(n)]}


def test_u06_zero_items_no_llm_call():
    llm = FakeLLM()
    out = make_select(llm, CRIT, 40, 8, 5)({"collected": []})
    assert out["picked"] == [] and llm.calls == []


def test_u07_unknown_index_dropped():
    sl = Shortlist(picks=[Pick(index=99, reason="r", event="a"), Pick(index=1, reason="r", event="b"),
                          Pick(index=-1, reason="r", event="c")])
    final = Shortlist(picks=[Pick(index=0, reason="r", event="b")])
    llm = FakeLLM({Shortlist: [sl, final]})  # 예선 → 본선
    out = make_select(llm, CRIT, 40, 8, 5)(_state(3))
    assert [a.title for a in out["picked"]] == ["Title 1"]
    bad_final = Shortlist(picks=[Pick(index=99, reason="r", event="a")])
    out2 = make_select(FakeLLM({Shortlist: [sl, bad_final]}), CRIT, 40, 8, 5)(_state(3))
    assert out2["picked"] == []


def test_u08_same_event_kept_once():
    sl = Shortlist(picks=[Pick(index=0, reason="r", event="모델 출시"), Pick(index=1, reason="r", event="모델 출시"),
                          Pick(index=2, reason="r", event="가격 인상")])
    out = make_select(FakeLLM({Shortlist: sl}), CRIT, 40, 8, 5)(_state(3))
    assert [a.title for a in out["picked"]] == ["Title 0", "Title 2"]


def test_batches_prelim_then_final():
    llm = FakeLLM()
    out = make_select(llm, CRIT, batch=10, pass_n=2, target=3)(_state(25))
    assert llm.count(Shortlist) == 3 + 1  # 예선 3묶음 + 본선
    assert len(out["picked"]) == 3
    assert "25 → 예선 6 → 3건" in out["log"][0]


def test_target_cap_when_llm_returns_more():
    sl = Shortlist(picks=[Pick(index=i, reason="r", event=f"e{i}") for i in range(6)])
    out = make_select(FakeLLM({Shortlist: sl}), CRIT, 40, 8, 2)(_state(6))
    assert len(out["picked"]) == 2


def test_prelim_failure_skipped_final_failure_raises():
    llm = FakeLLM({Shortlist: [LLMError("x"), None, None]})
    out = make_select(llm, CRIT, batch=2, pass_n=1, target=1)(_state(4))
    assert any("건너뜀" in line for line in out["log"])
    llm2 = FakeLLM({Shortlist: LLMError("x")})
    with pytest.raises(LLMError):
        make_select(llm2, CRIT, 40, 8, 5)(_state(3))
