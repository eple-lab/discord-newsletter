"""Discord 발행기 단위 테스트 U-13, U-14, U-15, U-18, U-19, C-05, C-06, C-10.

하는 일
1. 0건이면 "새 소식 없음" 카드 1장, 긴 입력과 많은 기사는 한도 안으로 자르는지 확인한다.
2. DRY_RUN 기본에서는 전송하지 않고, 실제 전송 때 allowed_mentions가 들어가며, 오류에 웹훅 주소가 없는지 확인한다.
3. footer에 프로바이더·모델(과 보안 경고)이 보이는지 확인한다.

근거: docs/05-test-strategy.md 2 (U-13 ~ U-19) · D-0010

이력
2026-12-18  eple  처음 작성 — Discord 테스트
"""
import pytest
import requests

from newsletter.domain.models import RunInfo
from newsletter.publishers.base import PublishError
from newsletter.publishers.discord import (DiscordPublisher,
                                           build_embeds, embed_size)
from tests.fakes import FakeResponse, briefing

INFO = RunInfo(provider="anthropic", model="claude-sonnet-5-5")
URL = "https://discord.example/api/webhooks/SECRET-ID/SECRET-TOKEN"


def test_u13_zero_articles_single_card():
    embeds = build_embeds("2026-12-18", [], INFO)
    assert len(embeds) == 1 and "새 소식이 없습니다" in embeds[0]["description"]


def test_u14_limits_long_input():
    long = [briefing(i, headline="제" * 400, summary="요" * 5000, why="이" * 500) for i in range(11)]
    embeds = build_embeds("2026-12-18", long, INFO)
    assert len(embeds) <= 10
    assert all(len(e["title"]) <= 256 and len(e["description"]) <= 4096 for e in embeds)
    assert embed_size(embeds) <= 5800
    assert len(embeds) >= 2  # 머리말 + 최소 한 건은 남는다


def test_embed_count_limit_with_short_articles():
    embeds = build_embeds("2026-12-18", [briefing(i) for i in range(12)], INFO)
    assert len(embeds) == 10
    assert "9건" in embeds[0]["description"]  # 머리말은 실제 남은 건수를 말한다


def test_u15_no_send_by_default_and_dry_run():
    calls = []
    pub = DiscordPublisher(URL, dry_run=True, post=lambda *a, **k: calls.append(1), out=lambda s: None)
    assert pub.publish("d", [briefing(0)], INFO) is False and calls == []


def test_u18_footer_shows_provider_and_model():
    footer = build_embeds("d", [briefing(0)], INFO)[0]["footer"]["text"]
    assert "생성: anthropic / claude-sonnet-5-5" in footer and "보안 경고" not in footer
    warn = build_embeds("d", [briefing(0)], RunInfo(provider="p", model="m", security_warnings=2))[0]["footer"]["text"]
    assert "생성: p / m · 보안 경고 2건" in warn
    assert "생성: anthropic" in build_embeds("d", [], INFO)[0]["footer"]["text"]


def test_footer_shows_security_details_within_limit():
    details = [f"[소스{i}] display:none · " + "가" * 500 for i in range(12)]
    info = RunInfo(provider="p", model="m", security_warnings=12, security_details=details)
    footer = build_embeds("d", [briefing(0)], info)[0]["footer"]["text"]
    assert footer.startswith("생성: p / m · 보안 경고 12건")
    assert "[소스0] display:none" in footer
    assert "외 " in footer                      # 다 못 보여 준 건수 표시
    assert len(footer) <= 2048                   # Discord footer 한도
    empty = build_embeds("d", [], info)[0]["footer"]["text"]
    assert "[소스0]" in empty                    # 기사 0건인 날에도 보인다


def test_u19_real_send_blocks_mentions():
    sent = {}

    def post(url, json, timeout):
        sent.update(url=url, json=json)
        return FakeResponse(status_code=204)

    pub = DiscordPublisher(URL, dry_run=False, post=post)
    assert pub.publish("d", [briefing(0, summary="@everyone 확인")], INFO) is True
    assert sent["json"]["allowed_mentions"] == {"parse": []}
    assert len(sent["json"]["embeds"]) == 2


def test_error_has_status_code_only_never_url():
    pub = DiscordPublisher(URL, dry_run=False, post=lambda *a, **k: FakeResponse(status_code=404))
    with pytest.raises(PublishError) as ei:
        pub.publish("d", [], INFO)
    assert "404" in str(ei.value) and "SECRET" not in str(ei.value)

    def boom(*a, **k):
        raise requests.ConnectionError(f"failed for {URL}")

    with pytest.raises(PublishError) as ei2:
        DiscordPublisher(URL, dry_run=False, post=boom).publish("d", [], INFO)
    assert "SECRET" not in str(ei2.value)


def test_missing_webhook_with_real_send_fails():
    with pytest.raises(PublishError):
        DiscordPublisher(None, dry_run=False).publish("d", [], INFO)
