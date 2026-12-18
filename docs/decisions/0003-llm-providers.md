# D-0003 LLM 프로바이더 3종과 표시 3곳

- 날짜: 2026-12-18 / 상태: 확정 (Gemini 기본 모델은 가정)

## 배경
참고 설계는 OpenAI `gpt-4.1-mini` 하나를 쓴다. eple은 개발할 때는 로컬 Claude로, 운영은 Claude API나 Gemini API로 돌리고 싶어 한다.

## 선택지
| 안 | 내용 |
| --- | --- |
| A | 참고 설계대로 OpenAI 하나 |
| B | Claude API 하나 |
| **C** | `claude_cli`(로컬 개발용) + `anthropic`(Claude API) + `google`(Gemini API), `LLM_PROVIDER`로 선택 |

"로컬 소넷"의 뜻도 두 가지로 확인했다: (1) 이 PC의 `claude` CLI를 구독으로 부르기, (2) Claude API 키로 Sonnet 모델 쓰기.

## 결정
C, 그리고 "로컬 소넷" = (1). eple: "로컬 소넷 사용하면서 개발하고 구글 API 사용 / 클로드 API 사용할 수 있도록 개발해 줘", "claude_cli: 로컬 개발용 — 이거 맞아. 개발용일 때는 늦어도 돼".

표시는 세 곳 모두: 실행 로그 첫 줄, Discord 머리말 footer, GitHub Actions(Variables `LLM_PROVIDER` + 실행 로그). eple: "클로드 API 사용인지 구글 API 사용인지 구분해 줘야 돼", "응 세 군데 다".

## 보완 (2026-12-18, 구현 후)
- `LLM_PROVIDER`가 비어 있으면 `claude_cli`를 쓴다. eple: "claude_cli로 설정". 구현 초안은 기본값 없이 실패하게 했다(버림). GitHub Actions는 워크플로가 `vars.LLM_PROVIDER || 'anthropic'`을 넣으므로 영향이 없다.
- Gemini 기본 모델 `gemini-4-hydrogen`, 한국어가 나쁘면 `gemini-3.8-flash`로 확정. Actions 기본 `anthropic` 확정. eple: "좋아".

## 근거
- 개발 중 반복 실행 비용을 줄인다(CLI는 키·과금 없음).
- 노드는 `LLMClient` 포트만 알기 때문에 프로바이더를 늘려도 노드는 그대로다(D-0002).
- Actions에는 CLI 로그인이 없으므로 `claude_cli`는 로컬 전용.

## 결과
- 기본 모델: `claude_cli`=`sonnet`, `anthropic`=`claude-sonnet-5-5`, `google`=`gemini-4-hydrogen`.
- 세부와 출처는 [03-llm-providers.md](../03-llm-providers.md).
- 버린 안: OpenAI(A). 참고 설계와 결과를 비교하기는 쉽지만 eple이 쓰는 프로바이더가 아니다.
