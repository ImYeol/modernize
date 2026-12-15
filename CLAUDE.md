# bakerydemo — 2022 Wagtail 사이트 현대화

2022년에 멈춘 이 사이트를 **Wagtail 8.1 · Django 6 · Python 3.12**로 올린다. 유저가 쓰는 기능은 그대로 둔다.

| 무엇 | 파일 |
|---|---|
| 지킬 것(요청서) | `notes/request.md` — 이대로 지킨다 |
| 풀 문제 · 완료 상태 · 확인 방법 | `notes/problems.md` |

## 폴더

| 폴더 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 요청서 · 체크리스트 · 분석 · 문제 기록 | 묻지 않고 쓴다 |
| `tests/expected/` | 테스트 기대값 | 고치지 않는다 |
| `requirements/` | 의존성 판 | 묻고 고친다 |
| `.claude/` | 스킬 · 권한 설정 | 묻고 고친다 |

## 실행 환경

가상환경을 활성화하지 않고 앱 Python을 직접 부른다. 명령은 이 `bakerydemo` 폴더에서 실행한다.

| OS · 셸 | 앱 Python |
|---|---|
| Windows PowerShell | `.\.venv\Scripts\python.exe` |
| macOS · Linux | `.venv/bin/python` |

- 아래 명령은 Windows PowerShell 표기다. 다른 OS에서는 위 표대로 Python만 바꾼다.
- 서버: `.\.venv\Scripts\python.exe manage.py runserver 8040` → http://127.0.0.1:8040/
- 테스트: `.\.venv\Scripts\python.exe manage.py test`
- 답과 보고는 한국어로 쓴다.

## 보고 형식

1. 결론 한 줄
2. 근거가 있는 표: 항목 | 결과 | 근거(파일:줄 · 명령 출력 · 문서)
3. 사람이 판단할 것

직접 확인하지 못한 것은 「추측」이라고 적는다.

## 공통 규칙

- 목표 판(Wagtail 8.1 · Django 6 · Python 3.12)으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값(`tests/expected/`)은 그대로 두고 멈춘 뒤 보고한다.
- 커밋과 push는 사람이 시킬 때만 하고, 할 때마다 허락을 받는다. 강제 push는 하지 않는다.
- 태그는 사람이 한다. `git tag`를 하지 않는다.
