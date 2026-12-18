"""중복 제거(link_key, drop_duplicates) 단위 테스트 U-01, U-02.

하는 일
1. utm_ 꼬리표만 떼고 idxno 같은 식별 파라미터는 남는지 확인한다.
2. utm만 다른 같은 글이 한 건으로 줄고, 다른 idxno는 구분되는지 확인한다.

근거: docs/05-test-strategy.md 2 (U-01, U-02) · D-0004

이력
2026-12-18  eple  처음 작성 — 중복 제거 테스트
"""
from newsletter.sources.dedup import drop_duplicates, link_key
from tests.fakes import article


def test_u01_link_key_strips_utm_keeps_idxno():
    key = link_key("https://x.com/n?utm_source=x&idxno=1")
    assert "idxno=1" in key
    assert "utm_" not in key


def test_u01_link_key_utm_only_at_end():
    assert link_key("https://x.com/n?idxno=1&utm_medium=m") == "https://x.com/n?idxno=1"


def test_u02_drop_duplicates_utm_only_difference():
    a = article(1).model_copy(update={"url": "https://x.com/n?utm_source=a&idxno=7"})
    b = article(2).model_copy(update={"url": "https://x.com/n?utm_source=b&idxno=7"})
    c = article(3).model_copy(update={"url": "https://x.com/n?idxno=8"})
    out = drop_duplicates([a, b, c])
    assert [x.title for x in out] == ["Title 1", "Title 3"]
