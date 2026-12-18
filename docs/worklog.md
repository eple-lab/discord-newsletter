# 작업 일지

## 2026-12-18 세션 1 (기획)
| 순서 | 요청 (eple) | 한 일 |
| --- | --- | --- |
| 1 | "수집·선별·요약·검수 5단계로 기사를 정리해 디스코드 웹훅으로 발행하는 뉴스레터 에이전트 프로그램을 만들 거야" | 요청 요약과 진행 순서 확인. 단계가 4개로 적혀 있어 5번째를 물음 → "발행" |
| 2 | 참고 노트북대로, LangGraph, 엔터프라이즈 구조, 오늘 안에 완료, 인터뷰 | 참고 노트북(수집부터 발행까지) 전체를 읽고 5단계 설계 정리. 인터뷰 1회차(Q1~Q4) |
| 3 | "파이썬은 uv 확인" | `uv 0.13.5`, uv Python 3.12.15 / 3.14.7 확인 → D-0007 |
| 4 | Q1~Q4 답, PC 환경 문서 읽기 | PC 환경 문서 확인, `claude` CLI 2.1.341 확인. 인터뷰 2회차(Q5~Q8) |
| 5 | Q5~Q8 답, 모델 ID·SDK를 docs에 | Claude API 스킬 문서, Gemini 공식 문서(aistudio.google.com) 확인. `claude --help`로 CLI 옵션 확인 |
| 6 | "docs에 문서 많이 남겨 줘" | docs 초안 작성: README, 00~06, decisions 0001~0010, worklog |

| 7 | "[실행] 구현 시작" | Sonnet 하위 에이전트에 구현 위임(파일 37개, 테스트 81개). 메인 세션이 pytest 재실행·핵심 파일 검토·개인정보 검색. User-Agent의 "course" 제거 |
| 8 | (이어서) | `claude_cli` 실제 RSS dry-run 성공: 63 → 16 → 5 → 5 → 5, 약 1분 반. docs 03·04·05·06 갱신, 07-runbook·programs 추가 |

| 9 | ".env 넣었어, 발행해" | 1차 실패(`.env` 저장 8초 전에 실행, 보낸 것 없음) → 원인 확인 후 2차 성공: 4건 발행, 검수 불합격 1건 |

| 10 | 가정 3건 확정, "LLM_PROVIDER는 claude_cli로", "보안 경고 내용도 footer에", README·제안·커밋 진행 | Q-01·Q-03 추천대로, Q-02는 내용까지 footer에(최대 5줄·2048자). `LLM_PROVIDER` 기본 `claude_cli`. 테스트 82개. 루트 README 작성 |

### 하위 에이전트가 docs와 다르게 한 것 (검토 후 수용)
- 주석·alt·title·meta는 지시문 패턴이 있을 때만 탐지(워드프레스 블록 주석 오탐 방지).
- "system prompt"는 출력·무시 요구와 함께일 때만 탐지.
- `LLM_PROVIDER` 기본값 없음, Actions에서 `claude_cli` 거부.
- CLI 확인 호출 4회(지시 3회 초과, 가짜 python 스텁 파이프 때문).

### 커밋
- 아직 없음.

### 확인 못 한 것
- Gemini SDK의 `client.models.generate_content` 지원 여부와 최소 버전(새 문서에 없음).
- ~~`claude -p` 결과의 구조화된 값 위치~~ → `structured_output` (구현 때 확인)
- ~~`messages.parse`와 `fallbacks`~~ → `beta.messages.parse`가 받음 (SDK 시그니처로 확인, 실제 호출은 못 함)
- Anthropic·Gemini 실제 호출, GitHub Actions 실행.
