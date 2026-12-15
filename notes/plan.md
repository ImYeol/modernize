# 계획

목표 판(Wagtail 8.1 · Django 6 · Python 3.12)으로 올리는 방법이다. 늘 지킬 규칙은 [`CLAUDE.md`](../CLAUDE.md)에 있고, 이 파일은 그 규칙 아래에서 **무엇을 어떤 순서로 하는지**만 적는다.

## 순서

1. **기대값 먼저** — 원본(Python 3.10 · Wagtail 2.16)에서 [keep.md](keep.md)의 기능마다 테스트를 쓰고, 원본에서 통과시킨 결과를 `tests/expected/`에 기대값으로 남긴다. 이 뒤로 기대값은 고치지 않는다.
2. **올리기** — 새 Python 3.12 가상환경에 목표 판을 한 번에 설치하고(CLAUDE.md 「공통 규칙」), 아래 「바꿀 것」을 고친다.
3. **확인** — 같은 테스트를 새 판에서 돌린다. 실패하면 테스트와 기대값은 두고 멈춰 보고한다. [problems.md](problems.md)의 문제마다 「완료 상태」와 「확인」을 본다.
4. **따로 할 일** — 판 올리기와 다른 커밋으로 화면 JS · 보안 · 운영을 정리한다.

공식 문서는 Wagtail 기능 판을 하나씩 올리라고 권한다(2.16 → 8.1은 19단계, [gap.md](gap.md)). 이 저장소는 CLAUDE.md대로 한 번에 올리되, 아래 표의 「생긴 판」으로 어느 변경 때문에 깨졌는지 짚는다.

## 테스트로 지킬 것

[keep.md](keep.md)의 항목마다 무엇을 기대값으로 남길지다. 테스트는 바깥에서 보이는 것(HTTP 응답 · DB 값)만 보고, `wagtail.core` 같은 판마다 바뀌는 import를 쓰지 않는다 — 원본과 새 판에서 같은 테스트가 돌아야 하기 때문이다.

| 체크리스트 | 기대값으로 남길 것 | 원본 기준(2026-12-15) |
|---|---|---|
| 메뉴 | 위 메뉴 항목 · 순서, 메뉴만 따라가 모든 공개 페이지에 닿는지. ☰ 단추는 브라우저(375px)에서 열림 · 닫힘 | 홈 아래 Breads · Locations · Blog · Gallery · Contact us · About |
| 블로그 | `/blog/` 글 제목 순서, 태그 8개 각각의 글 목록 | 글 6개 · 태그 8개(baking, dessert, fermentation, fire, grain, sandwich, soda, yeast) |
| 빵 | 빵 11개 각각의 원산지 · 종류 문구 | 빵 11개 |
| 매장 | 매장 6개의 요일별 영업시간, 시각을 고정한 영업 중 · 영업 끝 문구 | 매장 6개. `is_open`은 `datetime.now()`를 쓴다 |
| 검색 | 검색어 몇 개(글 · 빵 · 매장 각각에만 있는 낱말 포함)의 결과 페이지 집합 | `/search/?q=` |
| 문의 | 다섯 칸을 채워 보내면 감사 화면 + 제출 1건 저장 | 필드 subject · your_name · your_email · purpose · body(모두 필수) |
| 외부 연동 API | `/api/v2/pages/` 목록 · 상세 응답 JSON 전체(호스트만 맞춤) | `total_count` 30, 한 쪽 20개. 목록 항목은 `id · title · meta{type, detail_url, html_url, slug, first_published_at, locale}` |
| 데이터 | 페이지별 id · 타입 · 제목 · slug · url_path · live · 본문 JSON 값, 이미지별 id · 제목 · 파일 경로 · 크기 | 페이지 31개(루트 포함) · 이미지 37개 |

- 데이터는 작업본 DB **복사본**에 새 판의 `migrate`를 돌린 뒤 비교한다(본문 TEXT → JSON 변환을 보는 것이 핵심이다).
- 테스트 이름이나 주석에 체크리스트 항목 이름을 적어, 실패하면 어느 기능이 깨졌는지 바로 보이게 한다.

## 바꿀 것

목표 판에 맞추려고 고칠 곳이다. 근거와 위험은 [problems.md](problems.md)의 문제 ID로 찾는다.

| 바꿀 것 | 위치 | 생긴 판 | 문제 ID |
|---|---|---|---|
| 의존성을 목표 판 범위로: `Django>=5.2`(6.0), `Willow[heif]>=1.11,<2`, `Pillow` 10.1 이상, `django-modelcluster>=6.5,<7`, `django-taggit>=5.0,<7`, `django-treebeard>=4.8,<6`, `djangorestframework>=3.18,<4`, `django-filter>=23.3`, `beautifulsoup4>=4.13.3,<5`, `draftjs_exporter>=7.3,<8`, `django-debug-toolbar` 9.0 이상 | `requirements/base.txt` | — | `version-chain` · `relation-libs` · `api-libs` · `debug-toolbar` |
| `wagtail.core` → `wagtail`, `edit_handlers` → `panels`, `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` → `FieldPanel` (`wagtail updatemodulepaths`로 바꿀 수 있다) | `settings/base.py:60` 외 모델 · 뷰 · 템플릿 태그 · 명령 | 3.0(5.0에서 제거) | `core-rename` |
| `StreamField(..., use_json_field=True)` + 마이그레이션(6.0부터는 옵션 자체가 효과 없음) | 페이지 본문 7곳 | 3.0 · 5.0 | `streamfield-json` |
| `classname="full"` 삭제 | `base/models.py:359` | 4.0 | — |
| `wagtail.search.models.Query` → `wagtail.contrib.search_promotions.models.Query`, 검색 기록은 `copy_daily_hits_from_wagtailsearch`로 옮김 | `search/views.py:6,38,41` | 5.0 | `search-query-move` |
| `wagtailfontawesome` 제거 → `{% fontawesome_css %}` 삭제, 푸터 · 빵 부스러기 아이콘을 SVG로, `setuptools` 고정 해제 | `templates/includes/head.html:30-31`, `footer.html`, `breadcrumbs.html` | 5.0 · 6.0 | `fontawesome` |
| `wagtail.contrib.modeladmin` → Snippet `ViewSet` · `SnippetViewSetGroup`(메뉴 그룹 둘, People 목록 열 · 필터 재현), `menu_icon` → 내장 아이콘 | `base/wagtail_hooks.py`, `settings/base.py:57` | 6.0 | `modeladmin` |
| 검색 설정 `INDEX` → `INDEX_PREFIX` | `settings/base.py:182` | 8.0 | `search-results` |
| `BASE_URL` → `WAGTAILADMIN_BASE_URL`, `USE_L10N` 삭제 | `settings/dev.py:8`, `settings/production.py:34`, `settings/base.py:152` | 3.0 · Django 5.0 | — |
| 운영: `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE` → `STORAGES`, ES 5 백엔드 정리, 운영 의존성 갱신 | `settings/production.py`, `requirements/production.txt` | Django 5.1 · Wagtail 6.0 | `production-deps` |

## 따로 할 일

판 올리기와 **다른 커밋**으로 한다.

- **화면 JS**: html5shiv · respond 삭제(`head.html:45-47`). ☰ 메뉴와 하위 메뉴를 의존성 없는 JS로 다시 쓰고 jQuery · bootstrap.js를 뺀다(`base.html:42-43`). 브라우저 테스트가 먼저 있어야 한다. Bootstrap 3 CSS는 화면 비교 테스트 없이 바꾸지 않는다.
- **보안**: `SECRET_KEY` · Google Maps 키를 환경 변수로, `DEBUG` 기본값 off, debug_toolbar는 DEBUG일 때만 연결(사람이 정한다).
- **배포 흔적**: Travis · Vagrant · Gitpod · Heroku 파일을 남길지 사람이 정한다.

## 완료 기준

- [keep.md](keep.md)의 항목이 모두 새 판에서 기대값과 같다.
- 목표 판에서 `manage.py check`와 `manage.py test`가 통과하고, `pip check`에 충돌이 없다.
- `pip-audit`의 알려진 취약점이 0이다(남으면 건과 이유를 적는다). 원본은 140건.
- 테스트 통과가 완전한 동등성을 증명하지는 않는다 — 보고에 그대로 적는다.
