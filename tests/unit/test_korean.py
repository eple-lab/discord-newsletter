"""한글 비율 검사 단위 테스트.

하는 일
1. 순한글·순영어·혼합·글자 없음에서 비율과 판정을 확인한다.
2. 기준값 0.3 근처의 두 경계(0.23은 실패, 0.41은 통과)를 고정해 기준 변경을 잡는다.

근거: docs/05-test-strategy.md 2 (U-10, U-11) · D-0006

이력
2026-12-18  eple  처음 작성 — 한글 비율 테스트
"""
from newsletter.llm.korean import hangul_ratio, is_korean


def test_pure_cases():
    assert hangul_ratio("안녕하세요 반갑습니다") == 1.0
    assert hangul_ratio("hello world") == 0.0
    assert hangul_ratio("123 !!!") == 0.0
    assert not is_korean("")


def test_threshold_boundaries():
    low = "가나다 abcdefghij"      # 3/13 = 0.23
    high = "가나다라마바사 abcdefghij"  # 7/17 = 0.41
    assert not is_korean(low)
    assert is_korean(high)


def test_brand_names_in_korean_sentence_pass():
    assert is_korean("OpenAI가 GPT 모델의 API 가격을 내렸습니다")
