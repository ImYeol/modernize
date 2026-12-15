"""notes/keep.md 「지킬 기능」 한 줄이 테스트 하나다.

지키는 것은 「옳은 동작」이 아니라 2022년 원본의 「지금 동작」이다. 기대값은 원본
(태그 legacy-start, .venv의 Python 3.10 · Wagtail 2.16)이 낸 출력이고 `tests/expected/`에 있다.
원본의 버그도 그대로 지키며, 아래와 support.py에 「원본 버그 표시」로 적어 둔다.

원본 버그 표시(고치지 않고 지킨다):
- 블로그: 태그 링크 주소에 끝 `/`가 없어 한 번 301로 돌아간다(`/blog/tags/baking` → `/blog/tags/baking/`).
- 블로그: 태그 화면의 글 순서를 정해 두지 않았다. 목록(`/blog/`)은 날짜 내림차순인데 태그 화면은 트리 순서다.
- 검색: 빵 결과의 이름표만 「Bread」로 쌍점이 없다(「Blog post:」 · 「Location:」과 다름).
- 검색: 결과 화면에 쪽 넘김이 없다. 10개가 넘으면 뒤의 결과는 볼 수 없다.
- 매장: 영업 상태는 `datetime.now()`(서버 OS 지역 시각)로 정한다. 테스트는 시각을 고정해 피한다.
- 매장: 「Hof」 매장 주소는 `/locations/new-york/`, 「Vik」은 `/locations/london/`처럼 slug와 이름이 다르다.
- 문의: Purpose 고르기 칸은 필수인데 HTML에 required 표시가 없다(화면의 * 표시는 있다).
"""
from .support import SiteTestCase, observe_blog, observe_breads, observe_contact, observe_api, \
    observe_data, observe_locations, observe_menu, observe_search, load_expected


class KeepTests(SiteTestCase):
    def test_menu(self):
        """메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다.

        ☰ 단추를 눌러 메뉴가 열리는 것은 JS 동작이라 이 테스트로는 보지 못한다.
        여기서는 모든 화면에 메뉴 단추(이름 「Toggle navigation」)와 메뉴 링크가 있는지만 본다.
        """
        observed = observe_menu(self)
        self.assertMatchesExpected("menu", observed)
        reached = {v["url"] for v in observed["visited"] if v["status"] == 200}
        for page in load_expected("data")["pages"]:
            if page["live"] and page["depth"] > 2:
                url = page["url_path"][len("/home"):]
                self.assertIn(url, reached, f"링크로 닿지 않는 화면: {url}")

    def test_blog(self):
        """블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다."""
        observed = observe_blog(self)
        self.assertMatchesExpected("blog", observed)
        posts = {href for _, href in observed["list_links"] if href.startswith("/blog/") and "/tags/" not in href}
        for tag, result in observed["by_tag"].items():
            shown = {href for _, href in result["links"]}
            self.assertTrue(shown and shown <= posts, f"태그 {tag}: 글 목록에 없는 글이 섞였다")

    def test_breads(self):
        """빵: 빵마다 원산지와 종류가 보인다."""
        observed = observe_breads(self)
        self.assertMatchesExpected("breads", observed)
        for bread in observed["breads"]:
            self.assertEqual((len(bread["origin"]), len(bread["type"])), (1, 1), bread["url"])

    def test_locations(self):
        """매장: 영업시간과 영업 상태 문구가 보인다(시각 고정: 수 10:30 · 일 23:30 UTC)."""
        observed = observe_locations(self)
        self.assertMatchesExpected("locations", observed)
        for item in observed["locations"]:
            self.assertTrue(item["hours"], item["url"])
            for when, texts in item["status_text"].items():
                self.assertEqual(len(texts), 1, f"{item['url']} {when}")

    def test_search(self):
        """검색: 검색하면 맞는 글 · 빵 · 매장이 나온다."""
        self.assertMatchesExpected("search", observe_search(self))

    def test_contact(self):
        """문의: 문의를 보내면 감사 화면이 뜬다(제출 1건 저장 · 메일 1통도 함께 본다)."""
        observed = observe_contact(self)
        self.assertMatchesExpected("contact", observed)
        self.assertEqual(observed["submission"]["added"], 1)
        self.assertEqual(len(observed["mail"]), 1)

    def test_api(self):
        """외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다."""
        self.assertMatchesExpected("api", observe_api(self))

    def test_data(self):
        """데이터: DB의 페이지와 이미지가 그대로다.

        예제 데이터를 넣은 테스트 DB를 본다. 작업본 DB를 새 판으로 migrate한 결과는
        이 테스트가 아니라 plan.md 「테스트로 지킬 것」의 복사본 비교로 따로 본다.
        """
        self.assertMatchesExpected("data", observe_data(self))
