# 문제 기록 (초안)

[gap.md](gap.md)의 차이 분석을 문제 단위로 묶은 **초안**이다. 무엇을 올릴지는 사람이 고른다.

- 올린 기준: **올리기를 막는 줄**, 그리고 **[keep.md](keep.md)의 기능을 깨뜨릴 수 있는 줄**만 문제로 올렸다. 나머지는 맨 아래 「올리지 않은 줄」에 이유와 함께 모았다.
- 문제 ID는 이름으로 짓는다(번호를 쓰지 않으므로 넣거나 빼도 다른 ID가 바뀌지 않는다).
- **추측**: gap.md에서 직접 확인하지 못한 줄. 확인 방법을 돌려 보면 풀린다.
- 「단계」는 그 변화가 생긴 판이다. 목표 판으로 한 번에 올리므로(CLAUDE.md), 깨졌을 때 원인을 짚는 데 쓴다. 고칠 곳은 [plan.md](plan.md) 「바꿀 것」에 있다.
- 확인 방법의 `<venv>`는 그 단계의 가상환경이다(원본은 `.venv`, Python 3.12부터는 `.venv-312` 같은 새 가상환경). 명령은 `bakerydemo/` 폴더에서 친다.
- 「선택」 열은 사람이 고를 때 쓴다(예: `올림` · `보류` · `뺌`).

## 한눈에

| 문제 ID | 한 줄 | 막음 / 위험 | 체크리스트 | 함께 풀 문제 | 단계 | 선택 |
|---|---|---|---|---|---|---|
| `version-chain` | Python · Django · Wagtail · Pillow가 서로를 묶는다 | **막음** | 전부 | `relation-libs` · `api-libs` · `debug-toolbar` | 전 단계 | |
| `relation-libs` | taggit · modelcluster · treebeard가 너무 낮다 | **막음** | 블로그 · 빵 · 메뉴 | `version-chain` | Wagtail 4.0 ~ 목표 | |
| `api-libs` | DRF · django-filter가 낮고, 올리면 API 값이 바뀔 수 있다 | **막음** · 위험 | 외부 연동 API | `version-chain` | Django 5.2 ~ 목표 | |
| `core-rename` | `wagtail.core` · 옛 패널 이름이 없어진다 | **막음** | 전부 | `fontawesome` | Wagtail 3.0 ~ 5.0 | |
| `fontawesome` | wagtailfontawesome이 Wagtail 5.0부터 서버를 못 뜨게 한다 | **막음** | 전부 | `core-rename` · `modeladmin` | Wagtail 5.0 전 | |
| `modeladmin` | modeladmin이 Wagtail 6.0에서 없어진다 | **막음** | 전부 | `fontawesome` | Wagtail 6.0 | |
| `search-query-move` | 검색 `Query`가 옮겨져 URL 설정 전체가 깨진다 | **막음** | 전부(특히 검색) | `search-results` | Wagtail 5.0 | |
| `search-results` | 검색 결과가 바뀔 수 있다 | 위험 · 추측 | 검색 | `search-query-move` · `version-chain` | Wagtail 8.0 ~ 목표 | |
| `streamfield-json` | 페이지 본문 저장 형식이 TEXT → JSON으로 바뀐다 | 위험 | 데이터 · 빵 · 매장 · 블로그 | `core-rename` | Wagtail 3.0 ~ 5.0 | |
| `contact-submission` | 문의 제출 저장 형식과 폼 마크업이 바뀐다 | 위험 · 추측 | 문의 · 데이터 | — | Wagtail 3.0 · Django 5.2 | |
| `rendition-constraint` | 렌디션 제약 추가로 마이그레이션이 실패할 수 있다 | 위험(낮음 — 지금 중복 0건) | 데이터(이미지) | `version-chain` | Wagtail 7.0 | |
| `debug-toolbar` | 툴바가 항상 연결되어 있어 맞지 않으면 URL 전체가 깨진다 | 막음(범위) · 추측 | 전부 | `version-chain` | Django 4.1 ~ 6.0 | |
| `dotenv` | django-dotenv가 Python 3.12에서 도는지 모른다 | 위험 · 추측 | 전부 | — | Python 3.12 | |
| `production-deps` | 운영 의존성과 저장소 설정이 새 판을 따라가지 못한다 | 막음(운영) | 검색(운영) · 데이터(운영 이미지) | `version-chain` · `search-results` | Wagtail 6.0 · Django 5.2 | |

## 얽힘

함께 풀어야 하는 묶음이다. 한 묶음 안의 문제는 같은 단계에서 같이 고치지 않으면 다른 문제가 풀리지 않는다.

- **버전 사슬**: `version-chain` ↔ `relation-libs` ↔ `api-libs` ↔ `debug-toolbar` ↔ `production-deps`. Wagtail 판이 함께 오를 패키지 범위를 정하므로, 단계마다 이 다섯을 같이 맞춘다.
- **서버 시작**: `core-rename` → `fontawesome` → `modeladmin`. 셋 다 앱을 불러올 때 import 오류를 낸다. 하나라도 남으면 서버가 뜨지 않아 다른 문제를 확인할 수 없다. `fontawesome`은 `wagtail.core`에 기대므로 `core-rename`과 같이, 아이콘 글꼴 제거는 `modeladmin`의 `menu_icon='fa-…'`과 같이 푼다.
- **검색**: `search-query-move` → `search-results`. Query 이동을 먼저 풀어야 검색 화면이 뜨고, 그래야 결과를 비교할 수 있다.
- **본문 데이터**: `streamfield-json`은 `core-rename`(패널 · 모듈 이름)과 같은 Wagtail 3.0 단계에서 마이그레이션을 만든다.

---

## `version-chain` — Python · Django · Wagtail · Pillow가 서로를 묶는다

- **막음 / 위험**: 막음
- **체크리스트**: 전부(가상환경을 바꿔야 한다). 이미지가 걸린 데이터 · 빵 · 블로그 화면은 Pillow · Willow에 기댄다.
- **근거**
  - `requirements/base.txt:1-5`: `Django>=4.0,<4.1`, `wagtail>=2.16,<2.17`.
  - wagtail 2.16.3 `METADATA`: `Django<4.1`, `Pillow<10`, `Willow<1.5`, `beautifulsoup4<4.10`, `telepath<1` 등.
  - Wagtail 8.1(pypi): `requires_python >=3.11`, `Django>=5.2`, `Willow[heif]>=1.11.0,<2`, `beautifulsoup4>=4.13.3,<5`, `draftjs_exporter>=7.3.0,<8`. Django 6.0은 Python 3.12~3.14만 지원.
  - Pillow가 Python 3.12를 처음 지원한 판은 10.1.0(Django 6.0 노트). 지금 판은 Pillow 9.5.0.
  - 공식 문서는 Wagtail 기능 판을 하나씩 올리라고 한다(2.16 → 8.1은 19단계). 8.x에는 LTS가 없다.
- **완료 상태**: 목표 가상환경에 Python 3.12 · Django 6.0.x · Wagtail 8.1.x가 설치되어 있고, `pip check`가 충돌 없이 끝나며, `requirements/`가 그 판을 고정한다.
- **직접 해 볼 확인**
  ```bash
  python3 ../setup/kituv.py pip list -p .venv-312
  ```
  ```bash
  python3 ../setup/kituv.py pip check -p .venv-312
  ```
  `pip list`에 `wagtail 8.1.*` · `django 6.0.*` · `pillow` 10.1 이상, `pip check`에 충돌이 없으면 된다. Windows는 `py -3.12 ..\setup\kituv.py …`.
- **함께 풀 문제**: `relation-libs` · `api-libs` · `debug-toolbar` · `production-deps`

## `relation-libs` — taggit · modelcluster · treebeard가 너무 낮다

- **막음 / 위험**: 막음
- **체크리스트**: 블로그(태그 필터 · 저자), 빵(재료 · 원산지 연결), 메뉴(페이지 트리)
- **근거**: Wagtail 4.0 노트에서 django-taggit 3.0 이상. Wagtail 8.1은 `django-taggit>=5.0,<7`, `django-modelcluster>=6.5,<7`, `django-treebeard>=4.8,<6`. 지금 판은 taggit 2.1.0 · modelcluster 5.3 · treebeard 4.7.1.
- **완료 상태**: 세 패키지가 8.1 범위 안에 있고, 블로그 태그 화면 · 빵 상세 · 위 메뉴가 원본과 같은 결과를 낸다.
- **직접 해 볼 확인**
  - `pip list`에서 세 패키지의 판을 본다.
  - 원본 서버와 새 서버를 나란히 띄우고 비교한다: `/blog/tags/baking/`의 글 목록, `/breads/bagel/`의 원산지 · 종류 · 재료, 홈의 위 메뉴 항목.
- **함께 풀 문제**: `version-chain`

## `api-libs` — DRF · django-filter가 낮고, 올리면 API 값이 바뀔 수 있다

- **막음 / 위험**: 막음(판 범위) · 위험(값 변화, **추측**)
- **체크리스트**: 외부 연동 API(`/api/v2/pages/`의 항목 이름과 값)
- **근거**
  - Wagtail 8.1은 `djangorestframework>=3.18.0,<4`, `django-filter>=23.3`. DRF 3.18은 `django>=5.2`. 지금 판은 DRF 3.15.1 · django-filter 21.1.
  - 3.0~8.1 릴리스 노트에서 Pages API의 `meta` 키 · 날짜 표기 · `detail_url` 변경은 찾지 못했다. 페이지 모델에 `api_fields`가 없어 본문은 내보내지 않는다(`bakerydemo/api.py:13`).
  - DRF 판이 바뀌면 날짜 등 값 표기가 달라질 수 있다(**추측**).
  - 8.2부터 v2 API가 폐기 경고, 9.0에서 제거 예정(8.1은 그대로).
- **완료 상태**: 목표 판의 `/api/v2/pages/` 목록 · 상세 응답 JSON이 원본에서 저장한 응답과 키 · 값 모두 같다(호스트만 테스트 설정으로 맞춘다).
- **직접 해 볼 확인**
  - 원본 서버(`runserver 8040`)에서 http://127.0.0.1:8040/api/v2/pages/ 와 http://127.0.0.1:8040/api/v2/pages/34/ 응답을 파일로 저장한다.
  - 새 판 서버에서 같은 주소를 저장해 둘을 비교한다(`diff`). 차이가 없으면 풀린 것이다.
- **함께 풀 문제**: `version-chain`

## `core-rename` — `wagtail.core` · 옛 패널 이름이 없어진다

- **막음 / 위험**: 막음
- **체크리스트**: 전부(모델 · URL을 import할 때 오류)
- **근거**
  - Wagtail 3.0에서 이름이 바뀌고 5.0에서 제거됨: `wagtail.core` → `wagtail`, `wagtail.admin.edit_handlers` → `wagtail.admin.panels`, `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` → `FieldPanel`.
  - 쓰는 곳: `bakerydemo/settings/base.py:60`, `urls.py:9`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/blocks.py:3`, `base/models.py:8,16,19`, `blog/models.py:13-16,18,38`, `breads/models.py:7,10,14`, `locations/models.py:9-10,13`, `base/management/commands/load_initial_data.py:8`.
  - `PageChooserPanel`(`base/models.py:257-277`)은 `page_type`을 쓰지 않아 그대로 둘 수 있다.
- **완료 상태**: 마이그레이션 밖의 코드에 옛 이름이 0줄이고, Wagtail 5.0 단계에서 `manage.py check`가 오류 없이 끝난다.
- **직접 해 볼 확인**
  ```bash
  grep -rnE "wagtail\.core|edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" bakerydemo --include='*.py' | grep -v /migrations/
  ```
  ```bash
  <venv>/bin/python manage.py check
  ```
  첫 명령의 출력이 없고, 둘째 명령이 「System check identified no issues」로 끝나면 된다.
- **함께 풀 문제**: `fontawesome` · `streamfield-json`(같은 Wagtail 3.0 단계)

## `fontawesome` — wagtailfontawesome이 Wagtail 5.0부터 서버를 못 뜨게 한다

- **막음 / 위험**: 막음
- **체크리스트**: 전부(앱을 불러올 때 오류, 모든 화면에서 템플릿 오류)
- **근거**
  - `.venv/…/wagtailfontawesome/wagtail_hooks.py:11,13`: `wagtail.core`를 import하고, 실패하면 `wagtail.wagtailcore`로 넘어간다. 둘 다 Wagtail 5.0부터 없다(코드로 확인, 실행은 안 함).
  - 같은 파일 2행의 `pkg_resources` import 때문에 `setuptools==81.0.0`을 고정해 두었다(`../setup/lock-2022.txt:2`). 새 setuptools에 `pkg_resources`가 없는지는 **추측**이다.
  - 최신 1.2.1(2020)도 Wagtail 3 이상 지원을 적지 않았다. Wagtail 6.0에서 관리자 아이콘 글꼴이 없어졌다.
  - 템플릿: `templates/includes/head.html:30-31`의 `{% load wagtailfontawesome %}` `{% fontawesome_css %}`. 패키지를 빼면 이 줄이 모든 화면을 깨뜨린다.
  - 아이콘을 쓰는 곳(체크리스트 밖): `templates/includes/footer.html:9-27`, `templates/tags/breadcrumbs.html:11`.
- **완료 상태**: `wagtailfontawesome`이 설치 목록과 `INSTALLED_APPS`에 없고, 템플릿에 `fontawesome` 태그가 0줄이다. `setuptools` 고정이 풀려 있고, 모든 공개 화면이 200으로 뜬다.
- **직접 해 볼 확인**
  ```bash
  grep -rn "fontawesome" bakerydemo requirements --include='*.html' --include='*.py' --include='*.txt'
  ```
  ```bash
  python3 ../setup/kituv.py pip list -p <venv>
  ```
  첫 명령의 출력이 없고, 둘째 목록에 `wagtailfontawesome`이 없으면 된다. 그다음 서버를 띄워 홈 · 블로그 · 빵 · 매장 화면이 뜨는지 본다.
- **함께 풀 문제**: `core-rename` · `modeladmin`

## `modeladmin` — modeladmin이 Wagtail 6.0에서 없어진다

- **막음 / 위험**: 막음
- **체크리스트**: 전부(앱 시작 시 `wagtail_hooks.py`를 import)
- **근거**
  - Wagtail 6.0에서 `wagtail.contrib.modeladmin` 제거. 쓰는 곳: `bakerydemo/base/wagtail_hooks.py:1`, `settings/base.py:57`.
  - `menu_icon = 'fa-…'`(`base/wagtail_hooks.py:43,51,64`)은 6.0에서 아이콘 글꼴이 없어져 쓸 수 없다.
  - 바깥 패키지 `wagtail-modeladmin` 2.5.0은 Wagtail 7.0 · 7.4 · 8.0까지만 지원한다고 적었다(8.1은 **추측**).
- **완료 상태**: `modeladmin`이 코드 · 설정에 0줄이다. 관리자 메뉴에 「Bread Categories」(재료 · 종류 · 나라)와 「Bakery Misc」(People · FooterText) 그룹이 원본과 같은 항목으로 보이고, People 목록에 이름 · 직함 · 썸네일 열과 직함 필터가 있다.
- **직접 해 볼 확인**
  ```bash
  grep -rn "modeladmin" bakerydemo --include='*.py' | grep -v /migrations/
  ```
  출력이 없으면 된다. 그다음 http://127.0.0.1:8040/admin/ 에 로그인해 왼쪽 메뉴의 두 그룹과 People 목록을 원본과 나란히 본다.
- **함께 풀 문제**: `fontawesome`

## `search-query-move` — 검색 `Query`가 옮겨져 URL 설정 전체가 깨진다

- **막음 / 위험**: 막음
- **체크리스트**: 전부(특히 검색). `urls.py:11`이 검색 뷰를 import하므로, 이 import가 실패하면 모든 URL이 깨진다.
- **근거**: Wagtail 5.0에서 `wagtail.search.models.Query` → `wagtail.contrib.search_promotions.models.Query`. 쓰는 곳: `bakerydemo/search/views.py:6,38,41`. 검색 기록은 `copy_daily_hits_from_wagtailsearch`로 옮겨야 남는다(지금 4건).
- **완료 상태**: 검색 뷰가 새 위치의 `Query`를 쓰고, `/search/?q=bread`가 200으로 뜨며, 원본의 검색 기록 4건이 새 테이블에 남아 있다.
- **직접 해 볼 확인**
  ```bash
  grep -rn "wagtail.search.models" bakerydemo --include='*.py'
  ```
  출력이 없으면 된다. 서버에서 http://127.0.0.1:8040/search/?q=bread 가 뜨는지 보고, 관리자 「Promoted search results」에서 검색어를 고를 때 `chocolate` · `london` · `circus` · `bread`가 나오는지 본다.
- **함께 풀 문제**: `search-results`

## `search-results` — 검색 결과가 바뀔 수 있다

- **막음 / 위험**: 위험(**추측**)
- **체크리스트**: 검색(맞는 글 · 빵 · 매장이 나온다)
- **근거**
  - 검색 뷰는 모델마다 검색한 뒤 id로 모아 `Page`로 다시 걸러낸다(`bakerydemo/search/views.py:26-36`). 백엔드가 바뀌면 걸리는 집합이 달라질 수 있다.
  - Wagtail 8.1이 `modelsearch<1.4,>=1.3.2`를 새로 요구한다. 검색이 이 패키지로 옮겨 간 것으로 보인다(**추측**).
  - Wagtail 8.0에서 `WAGTAILSEARCH_BACKENDS`의 `INDEX`가 `INDEX_PREFIX`로 바뀌었다(`settings/base.py:182`). 오류가 날지 무시될지는 **추측**이다.
- **완료 상태**: 정해 둔 검색어마다(글 · 빵 · 매장 각각에만 있는 낱말 포함) 결과 페이지 집합이 원본과 같고, 설정에 `INDEX`가 없다(`INDEX_PREFIX`로 바뀌었다).
- **직접 해 볼 확인**
  - 원본과 새 서버에서 같은 검색어로 결과 제목 목록을 비교한다. 예: http://127.0.0.1:8040/search/?q=bread · `?q=london` · `?q=yeast` · `?q=bagel`.
  - `grep -n "'INDEX'" bakerydemo/settings/*.py`의 출력이 없으면 설정은 풀린 것이다.
- **함께 풀 문제**: `search-query-move` · `version-chain`

## `streamfield-json` — 페이지 본문 저장 형식이 TEXT → JSON으로 바뀐다

- **막음 / 위험**: 위험(Wagtail 5.0부터는 마이그레이션이 없으면 막음)
- **체크리스트**: 데이터(DB의 페이지), 빵 · 매장 · 블로그 본문
- **근거**
  - Wagtail 3.0에서 `use_json_field=True`가 생기고 5.0에서 필수, 6.0부터는 효과 없음. StreamField는 7곳: `bakerydemo/base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`.
  - 지금 DB는 본문을 `text` 형식으로 저장한다. 키트의 Python 3.12 SQLite 3.54.1은 JSON1을 지원한다(확인).
  - 변환한 뒤 값이 같은지는 **추측**이다(돌려 봐야 안다).
- **완료 상태**: 작업본 DB **복사본**에 마이그레이션을 돌린 뒤, 페이지 31개 각각의 본문 블록(타입 · 값)이 원본 DB와 같고, 화면의 본문도 같다.
- **직접 해 볼 확인**
  - 작업본 DB를 복사해 두고(`bakerydemodb` → 다른 이름), 새 판 설정이 그 복사본을 보게 한 뒤 `migrate`를 돌린다.
  - 두 DB에서 같은 페이지의 본문을 꺼내 비교한다. 예: `sqlite3 bakerydemodb "select page_ptr_id, body from base_homepage"`를 원본과 복사본에서 각각 돌려 JSON으로 읽어 비교.
  - 화면: `/about/` · `/breads/bagel/` · `/locations/london/` · `/blog/wild-yeast/` 본문을 원본과 나란히 본다.
- **함께 풀 문제**: `core-rename`(같은 Wagtail 3.0 단계)

## `contact-submission` — 문의 제출 저장 형식과 폼 마크업이 바뀐다

- **막음 / 위험**: 위험(**추측**)
- **체크리스트**: 문의(보내면 감사 화면), 데이터(보낸 문의)
- **근거**
  - Wagtail 3.0에서 `AbstractFormSubmission.form_data`가 JSONField로 바뀌었다. 지금은 `text`로 저장(2019년 제출 1건).
  - Django 5.0에서 폼 필드에 `aria-describedby` · `aria-invalid`가 붙고 div 렌더러가 기본이 되었다(`templates/base/form_page.html:42`의 `{{ field }}`). 마크업만 바뀌고 보내기 흐름은 그대로일 것으로 본다(**추측**).
  - 보내는 · 받는 주소 검사(3.0)는 DB 값(`us@example.com` · `you@example.com`)이 형식에 맞아 문제없다(확인).
- **완료 상태**: 새 판에서 올바른 값을 보내면 감사 화면이 뜨고 제출 1건이 저장된다. 원본의 2019년 제출이 관리자 제출 목록에 같은 값으로 보인다.
- **직접 해 볼 확인**
  - http://127.0.0.1:8040/contact-us/ 에서 다섯 칸을 채워 보내고 감사 화면을 본다. runserver 창에 알림 메일이 찍히는지도 본다.
  - http://127.0.0.1:8040/admin/forms/ 에서 2019년 제출(「What's up?」)과 방금 보낸 제출이 보이는지 본다.
- **함께 풀 문제**: 없음

## `rendition-constraint` — 렌디션 제약 추가로 마이그레이션이 실패할 수 있다

- **막음 / 위험**: 위험(**추측**). 중복 행이 있으면 Wagtail 7.0 마이그레이션이 멈춘다.
- **체크리스트**: 데이터(DB의 이미지)
- **근거**: Wagtail 7.0에서 렌디션 모델에 UniqueConstraint가 생겼다. 지금 렌디션 56건이 있다. 2026-12-15에 아래 중복 조회를 작업본 DB에 돌려 보니 중복은 0건이었다 — 지금 데이터로는 막히지 않을 것으로 보이며, 그 단계까지 렌디션이 새로 생기면 다시 본다. 8.0의 AVIF · WebP 변환 기본값 변경은 원본이 JPG라 해당 없다(확인).
- **완료 상태**: Wagtail 7.0 단계의 `migrate`가 오류 없이 끝나고, 이미지 37개의 id · 제목 · 파일 경로 · 크기가 원본과 같다.
- **직접 해 볼 확인**
  ```bash
  sqlite3 bakerydemodb "select image_id, filter_spec, focal_point_key, count(*) from wagtailimages_rendition group by 1,2,3 having count(*) > 1"
  ```
  출력이 없으면 중복이 없다. Wagtail 7.0 단계에서는 복사본 DB에 `migrate`를 돌려 오류가 없는지 본다.
- **함께 풀 문제**: `version-chain`

## `debug-toolbar` — 툴바가 항상 연결되어 있어 맞지 않으면 URL 전체가 깨진다

- **막음 / 위험**: 막음(판 범위) · 위험(**추측**)
- **체크리스트**: 전부
- **근거**: `requirements/base.txt:5`가 `django-debug-toolbar<4`로 묶는다(지금 3.8.1). Django 6에 맞는 판은 9.0.0(`django>=5.2`). `bakerydemo/urls.py:24`가 DEBUG와 상관없이 항상 연결하고, 미들웨어도 항상 켜 둔다. 3.8.1이 Django 6에서 깨지는지는 **추측**이다.
- **완료 상태**: 툴바 판이 그 단계의 Django를 지원하고(Django 6이면 9.0 이상), 모든 공개 화면이 200으로 뜬다. 툴바를 DEBUG일 때만 연결할지는 사람이 정한다(`ops.debug-toolbar`).
- **직접 해 볼 확인**: `pip list`에서 판을 보고, 서버를 띄워 홈 · `/__debug__/`가 뜨는지 본다.
- **함께 풀 문제**: `version-chain`

## `dotenv` — django-dotenv가 Python 3.12에서 도는지 모른다

- **막음 / 위험**: 위험(**추측**, 낮음)
- **체크리스트**: 전부(`manage.py`와 `wsgi.py`가 맨 먼저 부른다)
- **근거**: django-dotenv 1.4.1은 2017년 이후 갱신이 없고 Python 3.12 표기도 없다. 다만 표준 라이브러리(`os` · `re` · `sys` · `warnings`)만 쓴다. 쓰는 곳: `manage.py:5`, `bakerydemo/wsgi.py:12`.
- **완료 상태**: Python 3.12 가상환경에서 `manage.py`가 뜬다(또는 다른 방법으로 `.env`를 읽도록 바꿨다).
- **직접 해 볼 확인**
  ```bash
  .venv-312/bin/python manage.py check
  ```
  `.env`가 없다는 경고 말고 오류가 없으면 된다.
- **함께 풀 문제**: 없음

## `production-deps` — 운영 의존성과 저장소 설정이 새 판을 따라가지 못한다

- **막음 / 위험**: 막음(운영 설정에서만)
- **체크리스트**: 검색(운영 Elasticsearch), 데이터(운영의 이미지 파일 저장소)
- **근거**
  - `requirements/production.txt`: `elasticsearch==5.5.3` + `settings/production.py:54`의 `elasticsearch5` 백엔드(Wagtail 6.0에서 제거), `psycopg2<3`(Python 3.12는 2.9.9부터), `django-redis 5.2.0`(Django 4.0까지만 표기), `whitenoise<5.1`, `boto3 1.9.189`, `django-storages<1.9`, `dj-database-url 0.4.1`, `uwsgi`(지원 판 표기 없음).
  - `settings/production.py:92,101,110`의 `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`는 Django 5.1에서 제거되고 `STORAGES`로 바뀌었다. 그대로 두면 whitenoise 압축과 S3 · GCS 저장소가 조용히 꺼질 수 있다(**추측**).
  - 새 판에서 실제로 도는지는 **추측**이다(패키지 표기만 확인).
- **완료 상태**: 운영 설정(`DJANGO_SETTINGS_MODULE=bakerydemo.settings.production`)으로 `check --deploy`가 오류 없이 끝나고, `STORAGES`로 정적 · 미디어 저장소가 정해져 있다. 검색 백엔드는 범위 결정대로(ES 7 이상 또는 DB 백엔드)다.
- **직접 해 볼 확인**
  ```bash
  DJANGO_SETTINGS_MODULE=bakerydemo.settings.production DJANGO_SECRET_KEY=x <venv>/bin/python manage.py check --deploy
  ```
  ```bash
  grep -n "STATICFILES_STORAGE\|DEFAULT_FILE_STORAGE\|elasticsearch5" bakerydemo/settings/production.py
  ```
  첫 명령에 오류(ERROR)가 없고, 둘째 명령의 출력이 없으면 된다.
- **함께 풀 문제**: `version-chain` · `search-results`

---

## 올리지 않은 줄

gap.md에 있지만 막지도 않고 체크리스트 기능을 깨뜨리지도 않는다고 본 줄이다. 다른 문제에 합친 줄은 어디에 합쳤는지 적었다.

| gap.md의 줄 | 이유 |
|---|---|
| 패키지 · 올리는 방식(하나씩, 19단계) | 문제가 아니라 진행 방식이다. 이 저장소는 CLAUDE.md대로 한 번에 올린다([plan.md](plan.md) 「순서」). `version-chain`의 근거로만 쓴다. |
| 패키지 · 새로 들어오는 의존성 | 범위는 `version-chain`, 검색 영향은 `search-results`에 합쳤다. |
| 패키지 · setuptools 81.0.0 고정 | 고정한 이유가 wagtailfontawesome뿐이라 `fontawesome`에 합쳤다. |
| 코드 · `BASE_URL` | 관리자 알림 메일용이라 체크리스트(문의 메일 포함)와 무관하고, 남아 있어도 무시될 뿐 올리기를 막지 않는다. |
| 코드 · `USE_L10N` | 이미 `True`라 블로그 날짜 표기가 그대로일 것으로 본다(추측). 블로그 화면 비교 테스트에서 함께 드러난다. |
| 코드 · `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE` | 운영 설정에서만 쓰여 `production-deps`에 합쳤다. |
| 코드 · 블로그 태그 경로 `@route` · `serve_preview` | 4.0 노트상 정규식 경로가 그대로 동작한다(확인). `serve_preview`는 편집자 미리보기에만 영향. |
| 코드 · 문의 폼 주소 검사(`AbstractEmailForm`) | DB의 주소 형식이 맞아 문제없다(확인). 나머지는 `contact-submission`에 합쳤다. |
| 템플릿 · 문의 폼 `{{ field }}` | 마크업만 바뀔 것으로 보아 `contact-submission`에 합쳤다. |
| 템플릿 · `{% wagtailuserbar %}` · `pageurl` · `image` 태그 | 릴리스 노트에서 제거 기록을 찾지 못했다. 화면 비교 테스트에서 함께 드러난다. |
| 프런트 · jQuery · bootstrap.js | 정적 파일이라 판을 올려도 ☰ 메뉴는 그대로 동작한다. 깨질 위험은 걷어낼 때이며, 그건 판 올리기와 다른 일([plan.md](plan.md) 「따로 할 일」)이다. |
| 프런트 · FontAwesome 아이콘(푸터 · 빵 부스러기) | 체크리스트 밖이고, 패키지 제거와 함께 `fontawesome`에서 다룬다. |
| 프런트 · html5shiv · respond | IE8용 죽은 코드라 위험이 없다. |
| 데이터 · 검색 기록(Query · QueryDailyHits) | 체크리스트 밖(keep-candidates에만 있음)이고, `search-query-move`를 풀 때 함께 옮긴다. |
| 데이터 · PageRevision → Revision | 리비전이 0건이라 옮길 데이터가 없다(확인). |
| 데이터 · 기본 PK 형식 BigAutoField | 프로젝트가 `AutoField`로 정해 두어 프로젝트 모델의 PK가 바뀌지 않는다(확인). 바깥 앱은 추측이지만 체크리스트 값에는 영향이 없을 것으로 본다. |
