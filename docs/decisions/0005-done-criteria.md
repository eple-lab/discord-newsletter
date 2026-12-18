# D-0005 완료 기준과 역할 분담

- 날짜: 2026-12-18 / 상태: 확정

## 배경
마감은 오늘(2026-12-18). 외부에 올리는 일(Secrets 등록, push)은 사람이 확인해야 한다.

## 결정
완료 = 아래가 모두 된 상태. eple: "추천 + 디스코드 발행 확인까지. 로컬은 env, 깃헙은 Secrets 주입. Secrets 등록, push는 내가 할 거야."

| 항목 | 누가 |
| --- | --- |
| 코드·테스트·docs | Claude (구현은 Sonnet 하위 에이전트, 설계·검토는 메인 세션) |
| `uv run pytest` 통과 | Claude |
| 로컬 `DRY_RUN=0` 실제 Discord 발행 확인 | Claude가 실행, eple이 채널에서 확인 |
| `.github/workflows/daily.yml` 작성 | Claude |
| GitHub Secrets·Variables 등록 | eple |
| commit | Claude (보여 주고 확인받은 뒤) |
| push | eple |

## 결과
- 저장소: 지금 폴더 `discord-newsletter`, 이미 공개 저장소(eple: "지금도 공개야, gh 쓰면 돼").
- 웹훅 주소는 eple이 `.env`에 직접 넣는다(대화창에 적지 않는다).
