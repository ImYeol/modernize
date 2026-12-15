# 지킬 기능 후보 — 체크리스트에 없는 것

[keep.md](keep.md)에 없는데 코드에 있는 기능이다(조사 2026-12-15, `urls.py` · `api.py` → 앱별 `models.py` → `templates/`).
화면에서 확인한 뒤 넣을 것은 keep.md로 옮기고, 이 파일에서는 지운다. 넣지 않기로 한 것은 맨 아래 「넣지 않기로 한 것」에 이유와 함께 옮긴다.

- 확인할 곳은 원본 서버 `.venv/bin/python manage.py runserver 8040` 기준 주소다.
- 근거 경로는 저장소 루트(`bakerydemo/`) 기준이다.

## 유저가 보는 화면

- 메뉴: 위 메뉴의 하위 항목이 펼쳐진다
  - 근거: [bakerydemo/templates/tags/top_menu.html:7](../bakerydemo/templates/tags/top_menu.html:7) · [bakerydemo/templates/tags/top_menu_children.html:4](../bakerydemo/templates/tags/top_menu_children.html:4)
  - 확인할 곳: http://127.0.0.1:8040/ 위 메뉴의 ▾
- 공통: 화면마다 지나온 경로(빵 부스러기)가 보인다
  - 근거: [bakerydemo/templates/tags/breadcrumbs.html:8](../bakerydemo/templates/tags/breadcrumbs.html:8) · [bakerydemo/base/templatetags/navigation_tags.py:79](../bakerydemo/base/templatetags/navigation_tags.py:79)
  - 확인할 곳: http://127.0.0.1:8040/breads/bagel/
- 공통: 아래쪽에 푸터 문구와 GitHub · Twitter · Wagtail 링크 아이콘이 보인다
  - 근거: [bakerydemo/templates/includes/footer.html:8](../bakerydemo/templates/includes/footer.html:8) · [bakerydemo/templates/includes/footer.html:32](../bakerydemo/templates/includes/footer.html:32)
  - 확인할 곳: 아무 화면의 맨 아래
- 공통: 탭 제목과 검색 엔진용 설명이 페이지의 SEO 제목 · 설명으로 나온다
  - 근거: [bakerydemo/templates/includes/head.html:11](../bakerydemo/templates/includes/head.html:11) · [bakerydemo/templates/includes/head.html:23](../bakerydemo/templates/includes/head.html:23)
  - 확인할 곳: 브라우저 탭 제목, 페이지 소스의 `<meta name="description">`
- 홈: 큰 그림 · 소개 문구 · 이동 단추 · 홍보 칸이 있고, 추천 칸 세 곳에 하위 페이지가 4 · 3 · 6개 보인다
  - 근거: [bakerydemo/templates/base/home_page.html:13](../bakerydemo/templates/base/home_page.html:13) · [:30](../bakerydemo/templates/base/home_page.html:30) · [:43](../bakerydemo/templates/base/home_page.html:43) · [:83](../bakerydemo/templates/base/home_page.html:83) · [:108](../bakerydemo/templates/base/home_page.html:108)
  - 확인할 곳: http://127.0.0.1:8040/
- 블로그: 태그 화면의 글 순서가 그대로다
  - 근거: 목록 화면은 게시일 역순([bakerydemo/blog/models.py:173](../bakerydemo/blog/models.py:173))인데, 태그 화면은 정렬이 없다([bakerydemo/blog/models.py:206](../bakerydemo/blog/models.py:206)). 두 화면의 순서가 다를 수 있다
  - 확인할 곳: http://127.0.0.1:8040/blog/ 와 http://127.0.0.1:8040/blog/tags/baking/ 의 순서 비교
- 블로그: 없는 태그를 열면 블로그 목록으로 돌아가고 「There are no blog posts tagged with …」 안내가 뜬다
  - 근거: [bakerydemo/blog/models.py:185](../bakerydemo/blog/models.py:185) · [bakerydemo/templates/includes/messages.html:1](../bakerydemo/templates/includes/messages.html:1)
  - 확인할 곳: http://127.0.0.1:8040/blog/tags/none/
- 블로그: 목록 위에 태그 모음이 있고, 글마다 게시일과 저자가 보인다
  - 근거: [bakerydemo/templates/blog/blog_index_page.html:16](../bakerydemo/templates/blog/blog_index_page.html:16) · [:38](../bakerydemo/templates/blog/blog_index_page.html:38)
  - 확인할 곳: http://127.0.0.1:8040/blog/
- 블로그: 글 화면에 저자 사진 · 이름, 게시일, 태그 단추가 보인다
  - 근거: [bakerydemo/templates/blog/blog_page.html:17](../bakerydemo/templates/blog/blog_page.html:17) · [:26](../bakerydemo/templates/blog/blog_page.html:26) · [:35](../bakerydemo/templates/blog/blog_page.html:35)
  - 확인할 곳: http://127.0.0.1:8040/blog/wild-yeast/
- 빵: 빵 목록이 최신 게시순이고 12개씩 쪽이 나뉜다
  - 근거: [bakerydemo/breads/models.py:182](../bakerydemo/breads/models.py:182) · [bakerydemo/breads/models.py:195](../bakerydemo/breads/models.py:195) · [bakerydemo/templates/breads/breads_index_page.html:41](../bakerydemo/templates/breads/breads_index_page.html:41)
  - 확인할 곳: http://127.0.0.1:8040/breads/ (빵이 11개라 지금은 1쪽뿐)
- 빵: 빵마다 재료 목록이 보인다
  - 근거: [bakerydemo/templates/breads/bread_page.html:44](../bakerydemo/templates/breads/bread_page.html:44)
  - 확인할 곳: http://127.0.0.1:8040/breads/bagel/
- 매장: 매장 목록이 이름순이고, 매장마다 주소와 「Map」 링크가 있다
  - 근거: [bakerydemo/locations/models.py:116](../bakerydemo/locations/models.py:116) · [bakerydemo/templates/locations/locations_index_page.html:27](../bakerydemo/templates/locations/locations_index_page.html:27)
  - 확인할 곳: http://127.0.0.1:8040/locations/
- 매장: 매장 화면에 주소와 Google 지도가 보인다
  - 근거: [bakerydemo/templates/locations/location_page.html:70](../bakerydemo/templates/locations/location_page.html:70) · [:88](../bakerydemo/templates/locations/location_page.html:88)
  - 확인할 곳: http://127.0.0.1:8040/locations/london/ (지도는 API 키가 막혀 있으면 안 뜰 수 있다)
- 갤러리: 고른 이미지 묶음(컬렉션)의 사진이 모두 보인다
  - 근거: [bakerydemo/templates/base/gallery_page.html:16](../bakerydemo/templates/base/gallery_page.html:16) · [bakerydemo/base/templatetags/gallery_tags.py:11](../bakerydemo/base/templatetags/gallery_tags.py:11)
  - 확인할 곳: http://127.0.0.1:8040/gallery/
- 검색: 결과마다 「Blog post: / Location: / Bread」가 붙고, 결과가 없을 때와 검색어를 비웠을 때 문구가 다르다
  - 근거: [bakerydemo/templates/search/search_results.html:20](../bakerydemo/templates/search/search_results.html:20) · [:33](../bakerydemo/templates/search/search_results.html:33)
  - 확인할 곳: http://127.0.0.1:8040/search/?q=bread · `?q=zzz` · `?q=`
- 검색: 결과가 10개씩 끊긴다(화면에 쪽 넘김 링크는 없고 `?page=`로만 넘어간다)
  - 근거: [bakerydemo/search/views.py:48](../bakerydemo/search/views.py:48) · 템플릿에 쪽 넘김 없음([bakerydemo/templates/search/search_results.html:14](../bakerydemo/templates/search/search_results.html:14))
  - 확인할 곳: http://127.0.0.1:8040/search/?q=a&page=2
- 문의: 필수 칸을 비우고 보내면 오류와 함께 폼이 다시 뜬다
  - 근거: [bakerydemo/templates/base/form_page.html:29](../bakerydemo/templates/base/form_page.html:29) · [:37](../bakerydemo/templates/base/form_page.html:37)
  - 확인할 곳: http://127.0.0.1:8040/contact-us/ 에서 빈 채로 보내기
- 오류: 없는 주소를 열면 404 화면이 뜬다
  - 근거: [bakerydemo/templates/404.html](../bakerydemo/templates/404.html)
  - 확인할 곳: http://127.0.0.1:8040/nope/
- 기타: `/sitemap.xml`이 나오고, `/documents/`로 문서를 내려받을 수 있다(지금 문서 0개)
  - 근거: [bakerydemo/urls.py:22](../bakerydemo/urls.py:22) · [bakerydemo/urls.py:18](../bakerydemo/urls.py:18)
  - 확인할 곳: http://127.0.0.1:8040/sitemap.xml

## API

- 외부 연동 API: `/api/v2/pages/<id>/` 상세 응답의 항목 이름과 값도 그대로다
  - 근거: [bakerydemo/api.py:13](../bakerydemo/api.py:13)
  - 확인할 곳: http://127.0.0.1:8040/api/v2/pages/34/
- 외부 연동 API: `/api/v2/images/` · `/api/v2/documents/` 응답도 그대로다
  - 근거: [bakerydemo/api.py:14](../bakerydemo/api.py:14) · [bakerydemo/api.py:15](../bakerydemo/api.py:15)
  - 확인할 곳: http://127.0.0.1:8040/api/v2/images/

## 화면에 바로 안 보이는 결과

- 문의: 보낸 문의가 저장되어 관리자 화면의 제출 목록에 남는다
  - 근거: [bakerydemo/base/models.py:342](../bakerydemo/base/models.py:342)(`AbstractEmailForm`). 작업본 DB에 2019년 제출 1건이 있다
  - 확인할 곳: http://127.0.0.1:8040/admin/forms/
- 문의: 보내면 `us@example.com`으로 알림 메일(제목 「Contact message from Wagtail Demo site」)이 간다. 개발 설정에서는 서버 콘솔에 찍힌다
  - 근거: [bakerydemo/base/models.py:360](../bakerydemo/base/models.py:360) · [bakerydemo/settings/dev.py:5](../bakerydemo/settings/dev.py:5)
  - 확인할 곳: 문의를 보낸 뒤 runserver 창
- 검색: 검색어가 날짜별 횟수로 기록된다
  - 근거: [bakerydemo/search/views.py:38](../bakerydemo/search/views.py:38) · [:41](../bakerydemo/search/views.py:41)
  - 확인할 곳: 관리자 「Promoted search results」에서 검색어 고르기
- 리다이렉트: 관리자에서 만든 주소 리다이렉트가 동작한다(지금 0개)
  - 근거: [bakerydemo/settings/base.py:87](../bakerydemo/settings/base.py:87)
  - 확인할 곳: http://127.0.0.1:8040/admin/redirects/
- 데이터: 페이지 · 이미지 말고 스니펫(People · FooterText · Country · BreadIngredient · BreadType), 블로그 태그, 문의 제출, 검색 기록도 그대로다
  - 근거: [bakerydemo/base/models.py:26](../bakerydemo/base/models.py:26) · [bakerydemo/base/models.py:85](../bakerydemo/base/models.py:85) · [bakerydemo/breads/models.py:19](../bakerydemo/breads/models.py:19)
  - 확인할 곳: http://127.0.0.1:8040/admin/snippets/

## 넣지 않기로 한 것

| 날짜 | 후보 | 이유 |
|---|---|---|
| | | |
