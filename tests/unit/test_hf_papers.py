"""HF Daily Papers 어댑터 단위 테스트.

하는 일
1. 추천 수·기간 기준으로 거르고 번호로 주소를 만드는지 확인한다.
2. 형이 맞지 않는 글(칸 없음, 이상한 번호)은 버리는지 확인한다.

근거: docs/04-security.md 3 · D-0004

이력
2026-12-18  eple  처음 작성 — HF Papers 테스트
"""
from datetime import datetime, timedelta, timezone

from newsletter.sources.hf_papers import HfPapersSource
from tests.fakes import FakeResponse


def _paper(pid, upvotes=20, hours_ago=1, **kw):
    at = (datetime.now(timezone.utc) - timedelta(hours=hours_ago)).isoformat().replace("+00:00", "Z")
    p = {"id": pid, "title": f"Paper {pid}", "summary": "abstract text", "upvotes": upvotes, "submittedOnDailyAt": at}
    p.update(kw)
    return {"paper": p}


def test_filters_and_builds_url():
    data = [_paper("2501.00001"), _paper("2501.00002", upvotes=3), _paper("2501.00003", hours_ago=100)]
    calls = []
    src = HfPapersSource(lambda url, params=None: calls.append(params) or FakeResponse(data=data), 50, 10)
    items = src.fetch(24)
    assert [i.url for i in items] == ["https://huggingface.co/papers/2501.00001"]
    assert items[0].source == "HF Papers" and items[0].html == "abstract text" and calls == [{"limit": 50}]


def test_malformed_entries_dropped():
    data = [{"paper": {"title": "no id"}}, {"nope": 1}, _paper("../evil?x=1"), _paper("2501.00009", upvotes="many"), _paper("2501.00010")]
    items = HfPapersSource(lambda url, params=None: FakeResponse(data=data)).fetch(24)
    assert [i.url.rsplit("/", 1)[1] for i in items] == ["2501.00010"]
