# 현재 상황과 차이 분석

조사일 2026-12-15. 파일을 고치거나 설치하지 않고 읽기만 해서 조사했다.

## 현재 상황

| 구성 | 지금 | 목표 |
|---|---|---|
| Python | 3.10.22 | 3.12 |
| Django | 4.0.10(지원 끝난 비-LTS) | 6.0 |
| Wagtail | 2.16.3 | 8.1(LTS 아님) |
| 화면 JS | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond | 의존성 없는 JS |
| 아이콘 | wagtailfontawesome 1.1.4(FontAwesome 4 글꼴) | SVG |
| 테스트 | 0개(자동 점검은 멈춘 Travis CI뿐) | 체크리스트를 지키는 테스트 |

- **하나만 먼저 올릴 수 없다.** Python만 3.12로 → Pillow 9.5를 설치할 수 없고, 3.12를 지원하는 Pillow 10.1 이상은 Wagtail 2.16이 거부한다(`Pillow<10`). Django만 → Wagtail 2.16이 `Django<4.1`로 거부한다. Wagtail만 → 5.0부터 Django 4.0을 지원하지 않는다.
- **알려진 취약점 140건**(`pip-audit`): Pillow 71 · Wagtail 37 · Django 19 · DRF 7 · setuptools 3 · soupsieve 3. 다시 재기: `uv tool run pip-audit -r <잠금 파일> --no-deps --disable-pip`.
- **코드의 보안 문제**(판과 무관): `SECRET_KEY` · Google Maps 키가 코드에 있음(`settings/base.py`), `DEBUG = True`, `ALLOWED_HOSTS = ['*']`(`settings/dev.py`), debug_toolbar를 항상 연결(`urls.py:24`).
- **낡은 배포 흔적**: `.travis.yml` · `Vagrantfile` · `vagrant/` · `.gitpod.*` · `app.json` · `Procfile` · `runtime.txt` · `Dockerfile` · `docker-compose.yml` · `stellar.yaml`.

## 차이 분석

근거로 쓴 것:
- 설치된 판: `python3 ../setup/kituv.py pip list -p .venv` (Windows는 `py -3.12 ..\setup\kituv.py pip list -p .venv`)
- `.venv` 안 각 패키지의 `METADATA`(요구 범위)
- Wagtail 「Upgrading Wagtail」 지원 표, Wagtail 2.16 · 3.0 · 4.0 · 5.0 · 6.0 · 7.0 · 8.0 · 8.1 릴리스 노트 (`https://docs.wagtail.org/en/stable/releases/<판>.html`)
- Django 4.1~6.0 릴리스 노트 (`https://docs.djangoproject.com/en/dev/releases/<판>/`), PyPI 패키지 정보 (`https://pypi.org/pypi/<이름>/json`)

읽는 법:
- 「확인」 열의 **추측**은 문서나 코드로 직접 확인하지 못한 것이다.
- 「체크리스트」 열은 [keep.md](keep.md)의 기능 이름이다. **전부**는 서버나 URL 설정이 뜨지 않아 모든 기능이 멈춘다는 뜻이다.
- 근거 경로는 저장소 루트(`bakerydemo/`) 기준이다.

이 표를 문제 단위로 묶은 것은 [problems.md](problems.md)다.

| 구분 | 무엇 | 막음 / 위험 | 요구 범위 · 내용 | 체크리스트 | 근거 | 확인 |
|---|---|---|---|---|---|---|
| 패키지 | Python 3.10.22 | **막음** | Wagtail 8.1은 `requires_python >=3.11`, Django 6.0은 Python 3.12~3.14만 지원. 3.10은 Wagtail 8.0까지 쓸 수 있고, 3.12는 Wagtail 5.2부터 지원 | 전부(가상환경을 바꿔야 함) | pypi wagtail 8.1 · Django 6.0 노트 · 지원 표 | 확인 |
| 패키지 | `requirements/base.txt` 고정 범위 | **막음** | `Django>=4.0,<4.1`, `wagtail>=2.16,<2.17`, `wagtailfontawesome<1.2`, `django-debug-toolbar<4` | 전부 | `requirements/base.txt:1-5` | 확인 |
| 패키지 | wagtail 2.16.3 | **막음** | 직접 묶는 상한: `Django<4.1`, `Pillow<10`, `Willow<1.5`, `beautifulsoup4<4.10`, `django-filter<22`, `django-taggit<3`, `django-modelcluster<6`, `telepath<1` | 전부 | `.venv/…/wagtail-2.16.3.dist-info/METADATA` | 확인 |
| 패키지 | Django 4.0.10 | **막음** | Wagtail 5.0부터 Django 4.0 미지원, 8.1은 `Django>=5.2`(5.2 · 6.0 · 6.1). 거쳐야 할 Django 판: 4.0 → 4.1(Wagtail 4.0~4.2) → 4.2(5.0~7.3) → 5.2(7.0~) → 6.0(7.2~). Django 4.2는 2026-04-07에 지원이 끝났음 | 전부 | 지원 표 · djangoproject.com/download | 확인 |
| 패키지 | 올리는 방식 | 위험 | 공식 문서는 기능 판을 하나씩(건너뛰지 말고) 올리라고 함. 2.16 → 3.0 → … → 8.1이면 19단계. 8.x에는 LTS가 없음(8.1도 아님) | 전부 | docs.wagtail.org/en/stable/releases/upgrading.html | 확인 |
| 패키지 | Pillow 9.5.0 | **막음** | Python 3.12용 설치 파일이 처음 나온 판은 10.1.0인데, Wagtail 2.16은 `Pillow<10`을 요구. Wagtail 8.1은 `Pillow>=9.1.0` | 데이터(이미지), 빵 · 블로그 화면의 그림 | Django 6.0 노트 · Wagtail METADATA | 확인 |
| 패키지 | Willow 1.4.1 | **막음** | 8.1은 `Willow[heif]>=1.11.0,<2` | 데이터(이미지) | pypi wagtail 8.1 | 확인 |
| 패키지 | django-taggit 2.1.0 | **막음** | Wagtail 4.0은 3.0 이상, 8.1은 `>=5.0,<7` | 블로그(태그 필터) | Wagtail 4.0 노트 · pypi wagtail 8.1 | 확인 |
| 패키지 | django-modelcluster 5.3 | **막음** | 8.1은 `>=6.5,<7` | 블로그(저자), 빵(재료 · 원산지 연결) | pypi wagtail 8.1 | 확인 |
| 패키지 | django-treebeard 4.7.1 | **막음** | 8.1은 `>=4.8,<6` | 메뉴(페이지 트리) | pypi wagtail 8.1 | 확인 |
| 패키지 | djangorestframework 3.15.1 | **막음** · 위험 | 8.1은 `>=3.18.0`, DRF 3.18은 `django>=5.2`. DRF 판이 바뀌면 날짜 등 값의 표기가 달라질 수 있음 | 외부 연동 API(값) | pypi wagtail 8.1 · pypi djangorestframework | 범위 확인 · 값 변화는 **추측** |
| 패키지 | django-filter 21.1 · beautifulsoup4 4.9.3 · draftjs-exporter 2.1.7 | **막음** | 8.1은 `django-filter>=23.3`, `beautifulsoup4>=4.13.3,<5`, `draftjs_exporter>=7.3.0,<8` | 외부 연동 API(필터) | pypi wagtail 8.1 | 확인 |
| 패키지 | 새로 들어오는 의존성 | 위험 | 8.1이 새로 요구: `django-ninja`, `pydantic`, `django-tasks`, `modelsearch<1.4,>=1.3.2`, `laces`, `swapper`, `django-permissionedforms`. 검색이 `modelsearch` 패키지로 옮겨 간 것으로 보이며, 그러면 결과가 달라질 수 있음 | 검색 | pypi wagtail 8.1 | 범위 확인 · 검색 영향은 **추측** |
| 패키지 | wagtailfontawesome 1.1.4 | **막음** | `wagtail_hooks.py:11`이 `wagtail.core`를 import하고, 실패하면 `wagtail.wagtailcore`로 넘어감. 둘 다 Wagtail 5.0 이후에는 없어서 앱을 불러올 때 오류. 2행은 `pkg_resources`를 import. 최신 1.2.1(2020)도 Wagtail 3 이상 지원을 적지 않았고, Wagtail 6.0에서 아이콘 글꼴이 없어짐 | 전부(서버 시작 실패) | `.venv/…/wagtailfontawesome/wagtail_hooks.py:2,11,13` · Wagtail 6.0 노트 | 1.1.4는 코드로 확인(실행은 안 함) · 1.2.1의 동작은 **추측** |
| 패키지 | setuptools 81.0.0 고정 | 위험 | 고정한 이유는 위 패키지의 `pkg_resources`뿐. 취약점 3건은 84.1.0에서 고쳐짐. 새 setuptools에 `pkg_resources`가 없는지는 확인하지 못함 | 전부(위 패키지를 남기는 동안) | `../setup/lock-2022.txt:2` | **추측** |
| 패키지 | django-debug-toolbar 3.8.1 | 막음(범위) · 위험 | requirements가 `<4`로 묶음. Django 6에 맞는 판은 9.0.0(`django>=5.2`). `urls.py:24`가 DEBUG와 상관없이 항상 연결하므로, 툴바가 맞지 않으면 URL 설정 전체가 깨짐 | 전부 | `requirements/base.txt:5` · `bakerydemo/urls.py:24` · pypi | 범위 확인 · 3.8.1이 Django 6에서 깨지는지는 **추측** |
| 패키지 | django-dotenv 1.4.1 | 위험(낮음) | 2017년 이후 갱신 없음, Python 3.12 표기도 없음. 다만 표준 라이브러리(`os` · `re` · `sys` · `warnings`)만 씀 | 전부(manage.py · wsgi.py가 부름) | `manage.py:5` · `bakerydemo/wsgi.py:12` | **추측**(3.12에서 돌 것으로 봄) |
| 패키지 | 운영 의존성(`requirements/production.txt`) | 막음(운영) | `elasticsearch==5.5.3`(Wagtail 6.0에서 ES 5 백엔드 제거), `psycopg2<3`(3.12는 2.9.9부터), `django-redis 5.2.0`(Django 4.0까지만 표기, 7.0 필요), `dj-database-url 0.4.1`(2016), `boto3 1.9.189`(Python 3.7까지 표기), `django-storages<1.9`(최신 1.14.6도 Django 5.1까지만 표기), `whitenoise<5.1`(Django 6.0은 6.12), `uwsgi`(지원 판 표기 없음) | 검색(운영 ES) | `requirements/production.txt` · `bakerydemo/settings/production.py:54` · pypi | 표기는 확인 · Django 6에서 실제로 도는지는 **추측** |
| 코드 | `wagtail.core` import · `'wagtail.core'` 앱 | **막음** | 3.0에서 이름이 바뀌고 5.0에서 제거됨(`wagtail updatemodulepaths`로 바꿀 수 있음) | 전부 | `bakerydemo/settings/base.py:60` · `urls.py:9` · `search/views.py:5` · `base/templatetags/navigation_tags.py:3` · `base/blocks.py:3` · `base/models.py:16` · `blog/models.py:14` · `breads/models.py:10` · `locations/models.py:9` · `base/management/commands/load_initial_data.py:8` · Wagtail 5.0 노트 | 확인 |
| 코드 | `edit_handlers`, `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` | **막음** | 5.0에서 제거되어 모델을 import할 때 오류. `PageChooserPanel`은 `page_type`을 쓰지 않아 그대로 둘 수 있음 | 전부 | `base/models.py:8,19` · `blog/models.py:13,16,18,38` · `breads/models.py:7,14` · `locations/models.py:10,13` · 3.0 · 5.0 노트 | 확인 |
| 코드 | `wagtail.contrib.modeladmin`, `menu_icon='fa-…'` | **막음** | 6.0에서 제거. 바깥 패키지 `wagtail-modeladmin` 2.5.0은 Wagtail 7.0 · 7.4 · 8.0까지만 지원한다고 적음(8.1은 표기 없음). 아이콘 글꼴은 6.0에서 제거 | 전부(앱 시작 시 import) | `base/wagtail_hooks.py:1,43,51,64` · `settings/base.py:57` · 6.0 노트 · pypi wagtail-modeladmin | 확인 · 8.1 호환은 **추측** |
| 코드 | `wagtail.search.models.Query` | **막음** | 5.0에서 `wagtail.contrib.search_promotions.models`로 옮겨짐. `urls.py:11`이 검색 뷰를 import하므로 URL 설정 전체가 깨짐 | 전부(특히 검색) | `search/views.py:6,38` · `urls.py:11` · 5.0 노트 | 확인 |
| 코드 | 검색 설정 `'INDEX': 'bakerydemo'` | 위험 | 8.0에서 `INDEX`가 제거되고 `INDEX_PREFIX`로 바뀜. 오류가 나는지 그냥 무시되는지는 모름 | 검색 | `settings/base.py:182` · 8.0 노트 | **추측**(어떻게 될지) |
| 코드 | 검색 결과 | 위험 | 모델마다 검색한 뒤 id로 모아 `Page`로 다시 걸러냄. 백엔드나 `modelsearch`가 바뀌면 걸리는 페이지 집합이 달라질 수 있음 | 검색 | `search/views.py:26` | **추측** |
| 코드 | 외부 연동 API v2 | 위험 | 3.0~8.1 노트에서 Pages API의 `meta` 키 · 날짜 표기 · `detail_url` 변경은 찾지 못함. 페이지 모델에 `api_fields`가 없어 본문은 내보내지 않음. 8.2부터 v2가 폐기 경고, 9.0에서 제거 예정 | 외부 연동 API | `bakerydemo/api.py:13` · 8.0 · 8.1 노트 | 노트는 확인 · 실제 응답이 같은지는 **추측** |
| 코드 | `BASE_URL` | 위험(낮음) | 3.0에서 `WAGTAILADMIN_BASE_URL`로 이름이 바뀌고 5.0부터 읽지 않음. 관리자 알림 메일용이며 문의 메일과는 별개 | — | `settings/dev.py:8` · `settings/production.py:34` | 확인 |
| 코드 | `USE_L10N` | 위험(낮음) | Django 5.0에서 설정이 제거됨. 이미 `True`라 날짜 표기는 그대로일 것 | 블로그(게시일 표시) | `settings/base.py:152` · Django 5.0 노트 | 제거는 확인 · 표기 유지는 **추측** |
| 코드 | `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE` | 위험(운영) | Django 5.1에서 제거되고 `STORAGES`로 바뀜. 그대로 두면 whitenoise 압축과 S3 · GCS 저장소가 조용히 꺼질 수 있음 | 데이터(운영 이미지) | `settings/production.py:92,101,110` · Django 5.1 노트 | 제거는 확인 · 조용히 꺼지는지는 **추측** |
| 코드 | 블로그 태그 경로 `@route(r'^tags/…')` · `serve_preview` | 위험(낮음) | 4.0에서 `route`가 `re_path`로 넘어가며 정규식 경로는 그대로 동작. 같은 판에서 `serve`와 `serve_preview`가 분리됨(미리보기에만 영향) | 블로그(태그 필터) | `blog/models.py:181,200` · 4.0 노트 | 확인 |
| 코드 | 문의 폼(`AbstractEmailForm`) | 위험(낮음) | 3.0부터 보내는 · 받는 주소를 검사함. DB 값(`us@example.com` · `you@example.com`)은 형식이 맞음. 8.1의 MAILERS 변경은 Django 6.1에서만 해당 | 문의 | `base/models.py:342` · 3.0 · 8.1 노트 · DB 조회 | 확인 |
| 템플릿 | `{% load wagtailfontawesome %}` `{% fontawesome_css %}` | **막음**(패키지를 빼는 순간) | 모든 페이지가 `head.html`을 쓰므로, 태그 라이브러리가 없으면 모든 화면에서 템플릿 오류 | 전부 | `templates/includes/head.html:30-31` | 확인 |
| 템플릿 | 문의 폼 `{{ field }}` | 위험(낮음) | Django 5.0에서 필드에 `aria-describedby` · `aria-invalid`가 붙고 div 렌더러가 기본이 됨. 마크업만 바뀌고 보내기 흐름은 그대로일 것 | 문의 | `templates/base/form_page.html:42` · Django 5.0 노트 | **추측** |
| 템플릿 | `{% wagtailuserbar %}` · `pageurl` · `image` 태그 | 위험(낮음) | 노트에서 제거 기록을 찾지 못함 | 메뉴 · 빵 · 블로그 | `templates/base.html:8` | **추측**(안전할 것) |
| 프런트 | jQuery 1.12.4 · bootstrap.js 3.3.7 | 위험(올리기와는 무관) | 정적 파일이라 Wagtail · Django를 올려도 그대로 동작함. 다만 ☰ 메뉴가 이 둘에 기대므로 걷어낼 때 깨짐 | 메뉴(☰) | `templates/base.html:42-43` · `templates/includes/header.html:8` | 코드로 확인 |
| 프런트 | FontAwesome 아이콘(푸터 · 빵 부스러기) | 위험 | 아이콘 CSS가 wagtailfontawesome 패키지의 정적 파일에서 나옴. 패키지를 빼면 아이콘이 사라짐 | — (체크리스트 밖) | `templates/includes/footer.html:9` · `templates/tags/breadcrumbs.html:11` | 확인 |
| 프런트 | html5shiv · respond | 위험 없음 | IE8용 죽은 코드 | — | `templates/includes/head.html:45-47` | 확인 |
| 데이터 | StreamField 본문 TEXT → JSON 열 | 위험 | 5.0에서 `use_json_field` 마이그레이션 필요(6.0부터는 아무 효과 없는 옵션). 지금 DB는 `text` 형식. 키트의 Python 3.12 SQLite 3.54.1은 JSON1을 지원 | 데이터(페이지) · 빵 · 매장 · 블로그 본문 | `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` · 3.0 · 5.0 노트 · `sqlite3` 조회 | JSON1은 확인 · 변환해도 값이 같은지는 **추측**(돌려 봐야 앎) |
| 데이터 | 문의 제출 `form_data` → JSONField | 위험 | 3.0에서 바뀜. 지금은 `text`로 저장(2019년 제출 1건) | 문의(저장) · 데이터 | 3.0 노트 · `sqlite3` 조회 | 바뀜은 확인 · 결과는 **추측** |
| 데이터 | 검색 기록(Query · QueryDailyHits) | 위험 | 5.0에서 search_promotions로 옮겨짐. `copy_daily_hits_from_wagtailsearch`를 돌리지 않으면 기록(지금 4건)을 잃음 | — (keep-candidates) | 5.0 노트 | 확인 |
| 데이터 | 이미지 렌디션 56건 | 위험 | 7.0에서 렌디션 모델에 UniqueConstraint가 생김. 중복 행이 있으면 마이그레이션이 실패할 수 있음. 8.0의 AVIF · WebP 변환 변경은 원본이 JPG라 해당 없음 | 데이터(이미지) | 7.0 · 8.0 노트 · `sqlite3` 조회 · fixture 파일 이름 `.JPG` | 제약 추가는 확인 · 중복 여부는 **추측** |
| 데이터 | PageRevision → Revision | 위험 없음 | 4.0에서 바뀜. 지금 리비전이 0건 | 데이터 | 4.0 노트 · `sqlite3` 조회 | 확인 |
| 데이터 | 기본 PK 형식 BigAutoField | 위험(낮음) | Django 6.0 기본값이 바뀌지만 프로젝트가 `AutoField`로 정해 둠 | 데이터 | `settings/base.py:91` · Django 6.0 노트 | 프로젝트 모델은 확인 · 바깥 앱은 **추측** |
