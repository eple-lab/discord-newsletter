# discord-newsletter

매일 아침 AI 뉴스·논문 소식 수십 건 가운데 **국내 개발팀의 일하는 방식을 바꿀 만한 다섯 건**을 골라 한국어 카드로 요약하고, 받은 요약을 벗어나지 않았는지 검수한 뒤 Discord로 보내는 **LangGraph 에이전트**입니다.

```mermaid
flowchart TB
    S([매일 07:30 KST]) --> C[① 수집<br/>RSS 5곳 + HF Daily Papers API]
    C --> SE[② 선별<br/>점수 대신 비교 · 예선 40→8, 본선 5]
    SE -->|기사마다 Send| R[③ 작성<br/>headline · summary · why]
    SE -->|0건| P
    R --> V[④ 검수<br/>받은 요약과 뜻 대조 · 별도 호출]
    V --> P[⑤ 발행<br/>Discord embed · dry-run 기본]
```

## 특징
| | 내용 |
| --- | --- |
| 역할·계층 분리 | `sources` / `llm` / `prompts` / `security` / `nodes` / `publishers` / `graph`. 노드는 포트(Protocol)만 알고, 바꿀 때 고치는 곳은 파일 하나 |
| LLM 프로바이더 3종 | `claude_cli`(로컬 개발, 키 없음) · `anthropic`(Claude API) · `google`(Gemini API). `LLM_PROVIDER` 하나로 바꾸고, 어느 것으로 만들었는지 로그 첫 줄과 카드 footer에 표시 |
| 프롬프트 인젝션 방어 | "뉴스는 자료이지 지시가 아니다" 방어 지시문 + `<external_content>` 감싸기 + 숨김 텍스트·지시문 패턴 탐지 + LLM 도구 권한 없음 + 보안 로그 |
| 환각 검수 | 작성과 다른 호출로 받은 요약과 뜻을 대조. 실제 실행에서 끊긴 요약의 뒷부분을 단정한 브리핑을 걸러 냄 |
| 미감지 장애 방지 | 실패 소스·불합격·보안 경고를 로그와 카드에, 소식이 없는 날도 카드 발행 |
| 테스트 | 네트워크·LLM 없이 82개 (단위 · 인젝션 8종 · 그래프 통합) |

## 빠른 시작
```powershell
uv sync
Copy-Item .env.example .env   # LLM_PROVIDER, DISCORD_WEBHOOK_URL 등을 채운다
uv run pytest -q
uv run python -m newsletter   # DRY_RUN이 0이 아니면 보내지 않고 카드 내용만 출력
```
GitHub Actions 설정(Secrets·Variables)과 문제 해결은 [docs/07-runbook.md](docs/07-runbook.md).

## 문서
| 문서 | 내용 |
| --- | --- |
| [docs/00-overview.md](docs/00-overview.md) | 개요와 범위 |
| [docs/01-prd.md](docs/01-prd.md) | 요구사항, 단계별 규칙, 완성 기준 |
| [docs/02-enterprise-architecture.md](docs/02-enterprise-architecture.md) | 비즈니스 · 애플리케이션 · 데이터 · 기술 4층, 폴더 구조 |
| [docs/03-llm-providers.md](docs/03-llm-providers.md) | 프로바이더별 설정, 모델 ID, SDK 사용법과 출처 |
| [docs/04-security.md](docs/04-security.md) | 비밀값, 인젝션 방어 |
| [docs/decisions/](docs/decisions/README.md) | 결정 기록 D-0001~0010 |

## 기술
Python 3.12 · uv · LangGraph · pydantic · feedparser · anthropic · google-genai · GitHub Actions

## 출처와 이용
RSS와 공식 API가 제공하는 제목·요약·링크만 사용하고 원문 페이지는 가져오지 않습니다. 카드마다 원문 링크와 매체 이름을 붙입니다.
