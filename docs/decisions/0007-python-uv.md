# D-0007 Python 3.12 + uv

- 날짜: 2026-12-18 / 상태: 확정

## 배경
처음 노트북을 읽으려고 `python`을 불렀더니 아무것도 나오지 않았다. 이 PC의 `python`은 WindowsApps 가짜 실행 파일이다. eple: "파이썬은 uv 확인".

## 확인한 것 (2026-12-18)
- `uv 0.13.5`
- uv가 관리하는 Python: 3.14.7, 3.12.15
- PC 환경 문서도 같은 내용("Python은 uv로 부른다").

## 결정
Python **3.12** + uv 프로젝트(`pyproject.toml`, `uv.lock`). 실행은 `uv run python -m newsletter`, 테스트는 `uv run pytest`.

## 근거
- GitHub Actions 예시가 3.12를 쓴다. 로컬과 운영의 버전을 맞춘다.
- 3.14는 최신이라 LangGraph 등 의존성 호환을 확인하지 않았다(추측: 대부분 될 것).
- uv는 이미 설치되어 있어 새로 설치할 것이 없다.

## 결과
- Actions에서도 `astral-sh/setup-uv`로 같은 잠금 파일을 쓴다 [가정: 액션 버전은 구현 때 확인].
