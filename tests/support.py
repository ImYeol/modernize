"""기능 중심 테스트의 공통 도구.

- 같은 테스트를 원본(Wagtail 2.16)과 목표 판(Wagtail 8.1)에서 돌린다. 그래서 `wagtail.*`를
  import하지 않고, Django test client · 앱 레이블(`apps.get_model`) · SQL 표만 쓴다.
- 화면은 태그 구조나 class가 아니라 「보이는 글 조각」과 「링크(글자, 주소)」를 순서대로 뽑아 본다.
  모든 화면에 똑같이 나오는 머리 · 푸터 조각(chrome)은 빼고 본문만 견준다.
- 기대값은 `tests/expected/*.json`이다. 원본에서 `capture_expected.py`로 한 번 받았고, 고치지 않는다.
"""
import datetime as _dt
import json
import os
import shutil
import tempfile
from collections import deque
from contextlib import ExitStack, contextmanager
from html.parser import HTMLParser
from unittest import mock
from urllib.parse import urlsplit

from django.apps import apps
from django.conf import settings
from django.core.management import call_command
from django.db import connection
from django.test import Client, TestCase, override_settings

EXPECTED_DIR = os.path.join(os.path.dirname(__file__), "expected")
FIXTURE_DIR = os.path.join(settings.PROJECT_DIR, "base", "fixtures")

# 시각을 고정하는 두 순간(UTC). 매장의 영업 상태 문구가 시각에 따라 바뀌기 때문이다.
FIXED_TIMES = {
    "wed-10:30": _dt.datetime(2026, 12, 16, 10, 30),
    "sun-23:30": _dt.datetime(2026, 12, 20, 23, 30),
}
# 크롤과 다른 화면을 볼 때 쓰는 기본 시각.
DEFAULT_TIME = "wed-10:30"


# ---------------------------------------------------------------- 시각 고정
@contextmanager
def fixed_now(name):
    """`datetime.now()`와 `timezone.now()`가 고정한 순간을 돌려주게 한다.

    원본 버그 표시: 매장의 `is_open`은 `datetime.now()`(서버 OS의 지역 시각)를 쓴다.
    settings.TIME_ZONE(UTC)이 아니라 서버 시간대에 따라 문구가 달라진다. 여기서는 그 동작을
    고치지 않고, 두 함수가 같은 UTC 순간을 돌려주게 해서 시간대와 무관하게 만든다.
    """
    naive = FIXED_TIMES[name]
    aware = naive.replace(tzinfo=_dt.timezone.utc)

    class FixedDateTime(_dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return aware.astimezone(tz) if tz else naive

    with ExitStack() as stack:
        stack.enter_context(mock.patch("django.utils.timezone.now", lambda: aware))
        module = __import__("bakerydemo.locations.models", fromlist=["x"])
        if getattr(module, "datetime", None) is _dt.datetime:
            stack.enter_context(mock.patch.object(module, "datetime", FixedDateTime))
        elif getattr(module, "datetime", None) is _dt:
            stack.enter_context(mock.patch.object(module.datetime, "datetime", FixedDateTime))
        yield


# ---------------------------------------------------------------- 화면 읽기
SKIP_TAGS = {"script", "style", "head", "title", "noscript", "template", "svg"}
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


def _squash(text):
    return " ".join(text.split())


class Screen(HTMLParser):
    """한 화면에서 유저가 보는 것을 뽑는다: 제목, 글 조각, 링크, 단추, 폼 칸."""

    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.chunks = []
        self.links = []
        self.buttons = []
        self.fields = []
        self.labels = []
        self._stack = []
        self._skip = 0
        self._in_title = False
        self._links = []
        self._button = None
        self._label = None
        self._select = None
        self._option = None
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self._in_title = True
        if tag in SKIP_TAGS:
            self._skip += 1
        if tag not in VOID_TAGS:
            self._stack.append(tag)
        if tag == "a":
            self._links.append([a.get("href"), []])
        elif tag == "button":
            self._button = [a.get("aria-label", ""), []]
        elif tag == "label":
            self._label = []
        elif tag == "input" and a.get("type", "text") not in ("hidden",):
            self.fields.append({"name": a.get("name"), "kind": a.get("type", "text"),
                                "required": "required" in a, "value": a.get("value")})
        elif tag == "textarea":
            self.fields.append({"name": a.get("name"), "kind": "textarea", "required": "required" in a})
        elif tag == "select":
            self._select = {"name": a.get("name"), "kind": "select", "required": "required" in a, "options": []}
            self.fields.append(self._select)
        elif tag == "option" and self._select is not None:
            self._option = []

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag in SKIP_TAGS and self._skip:
            self._skip -= 1
        if tag in self._stack:
            while self._stack and self._stack.pop() != tag:
                pass
        if tag == "a" and self._links:
            href, words = self._links.pop()
            if href is not None:
                self.links.append([_squash(" ".join(words)), href])
        elif tag == "button" and self._button is not None:
            self.buttons.append(_squash(" ".join(self._button[1])) or self._button[0])
            self._button = None
        elif tag == "label" and self._label is not None:
            self.labels.append(_squash(" ".join(self._label)))
            self._label = None
        elif tag == "option" and self._option is not None:
            self._select["options"].append(_squash(" ".join(self._option)))
            self._option = None
        elif tag == "select":
            self._select = None

    def handle_data(self, data):
        if self._in_title:
            self.title += data
            return
        if self._skip:
            return
        text = _squash(data)
        if not text:
            return
        self.chunks.append(text)
        for _, words in self._links:
            words.append(text)
        for bucket in (self._button and self._button[1], self._label, self._option):
            if bucket is not None:
                bucket.append(text)

    @property
    def page_title(self):
        return _squash(self.title)


def screen(response):
    return Screen(response.content.decode("utf-8"))


# ---------------------------------------------------------------- 테스트 데이터
class SiteTestCase(TestCase):
    """원본 서버와 같은 예제 데이터(`load_initial_data`가 넣는 픽스처)를 넣은 테스트 DB.

    `load_initial_data` 명령을 그대로 부르지 않는 이유: 그 명령은 이미지 파일을 저장소의
    `bakerydemo/media/`로 복사한다. 여기서는 임시 MEDIA_ROOT로 복사해 저장소를 건드리지 않고,
    나머지(기본 Site · 환영 페이지 삭제, loaddata, update_index)는 명령과 같은 순서로 한다.
    """

    maxDiff = None

    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.mkdtemp(prefix="bakerydemo-test-media-")
        shutil.copytree(os.path.join(FIXTURE_DIR, "media"), cls._media, dirs_exist_ok=True)
        cls._media_override = override_settings(MEDIA_ROOT=cls._media)
        cls._media_override.enable()
        super().setUpClass()
        with fixed_now(DEFAULT_TIME):
            cls.site = crawl(Client())

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        Site = apps.get_model("wagtailcore", "Site")
        Page = apps.get_model("wagtailcore", "Page")
        Site.objects.filter(hostname="localhost").delete()
        for page in Page.objects.filter(title="Welcome to your new Wagtail site!"):
            page.delete()
        call_command("loaddata", os.path.join(FIXTURE_DIR, "bakerydemo.json"), verbosity=0)
        call_command("update_index", verbosity=0)

    # 각 테스트의 비교: 기대값 파일과 같은지 키마다 본다.
    def assertMatchesExpected(self, name, observed):
        expected = load_expected(name)
        observed = normalise(observed)
        self.assertEqual(sorted(observed), sorted(expected), f"{name}: 항목 이름이 다르다")
        for key in expected:
            with self.subTest(expected=name, key=key):
                self.assertEqual(observed[key], expected[key])


def normalise(value):
    return json.loads(json.dumps(value, ensure_ascii=False))


def load_expected(name):
    with open(os.path.join(EXPECTED_DIR, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- 사이트 한 바퀴
NOT_PAGES = ("/admin", "/django-admin", "/media/", "/static/", "/documents/", "/__debug__", "/api/",
             "/sitemap.xml", "/favicon.ico")


def _internal(href):
    parts = urlsplit(href)
    if parts.scheme and parts.netloc not in ("testserver", "localhost"):
        return None
    if parts.scheme not in ("", "http", "https"):
        return None
    path = parts.path
    if not path.startswith("/") or path.startswith(NOT_PAGES):
        return None
    return path + ("?" + parts.query if parts.query else "")


def crawl(client, start="/"):
    """`/`부터 화면 안의 링크만 따라가 닿는 화면을 모은다(검색 폼은 링크가 아니라 따라가지 않는다)."""
    seen, order, queue = {start}, [], deque([start])
    screens = {}
    while queue:
        url = queue.popleft()
        response = client.get(url)
        entry = {"url": url, "status": response.status_code}
        if response.status_code in (301, 302):
            entry["goes_to"] = response["Location"]
            nexts = [response["Location"]]
        elif response.status_code == 200 and "html" in response.get("Content-Type", ""):
            s = screen(response)
            screens[url] = s
            entry["title"] = s.page_title
            nexts = [href for _, href in s.links]
        else:
            nexts = []
        order.append(entry)
        for href in nexts:
            target = _internal(href)
            if target and target not in seen:
                seen.add(target)
                queue.append(target)

    pages = list(screens.values())
    chrome = set(pages[0].chunks)
    for s in pages[1:]:
        chrome &= set(s.chunks)
    common_links = [link for link in pages[0].links if all(link in s.links for s in pages[1:])]
    return {"visited": order, "screens": screens, "chrome": chrome, "common_links": common_links}


def main_chunks(site, s):
    """머리 · 푸터처럼 모든 화면에 있는 조각을 뺀 본문 글 조각."""
    return [c for c in s.chunks if c not in site["chrome"]]


def main_links(site, s):
    common = site["common_links"]
    return [link for link in s.links if link not in common]


def value_after(chunks, label):
    """「Origin」 같은 이름 바로 뒤의 조각(값)들."""
    return [chunks[i + 1] for i, c in enumerate(chunks[:-1]) if c == label]


# ---------------------------------------------------------------- 기능마다 볼 것
def observe_menu(case):
    site = case.site
    buttons = {}
    for url, s in site["screens"].items():
        buttons.setdefault(json.dumps(s.buttons, ensure_ascii=False), []).append(url)
    return {
        "visited": site["visited"],
        "common_links": site["common_links"],
        "buttons_on_pages": [{"buttons": json.loads(k), "pages": len(v)} for k, v in buttons.items()],
    }


def observe_blog(case):
    site, client = case.site, Client()
    out = {}
    with fixed_now(DEFAULT_TIME):
        index = screen(client.get("/blog/"))
        out["list_links"] = main_links(site, index)
        out["list_text"] = main_chunks(site, index)
        tags = [link for link in out["list_links"] if "/tags/" in link[1]]
        out["tag_links"] = tags
        out["by_tag"] = {}
        for text, href in tags:
            # 원본 버그 표시: 태그 링크 주소에 끝 `/`가 없어(`/blog/tags/baking`) 한 번 301로 돌아간다.
            # 원본 버그 표시: 태그 화면의 글 순서는 정해 두지 않았다(blog/models.py get_posts, order_by 없음).
            #   지금 나오는 순서를 그대로 지킨다.
            r = client.get(href, follow=True)
            s = screen(r)
            out["by_tag"][text] = {"status": r.status_code, "chain": [[u, c] for u, c in r.redirect_chain],
                                   "links": main_links(site, s), "text": main_chunks(site, s)}
        r = client.get("/blog/tags/")
        out["tags_root"] = {"status": r.status_code, "goes_to": r.get("Location")}
        r = client.get("/blog/tags/no-such-tag/", follow=True)
        out["unknown_tag"] = {"chain": [[u, c] for u, c in r.redirect_chain],
                              "text": main_chunks(site, screen(r))}
    return out


def observe_breads(case):
    site, client = case.site, Client()
    out = {}
    with fixed_now(DEFAULT_TIME):
        index = screen(client.get("/breads/"))
        out["list_links"] = main_links(site, index)
        out["list_text"] = main_chunks(site, index)
        out["breads"] = []
        for text, href in out["list_links"]:
            if not href.startswith("/breads/") or href.rstrip("/") == "/breads":
                continue
            s = screen(client.get(href))
            chunks = main_chunks(site, s)
            out["breads"].append({"url": href, "title": s.page_title,
                                  "origin": value_after(chunks, "Origin"),
                                  "type": value_after(chunks, "Type")})
    return out


def _hours(chunks):
    if "Opening hours" not in chunks:
        return []
    start = chunks.index("Opening hours") + 1
    end = chunks.index("Address") if "Address" in chunks else len(chunks)
    return chunks[start:end]


def observe_locations(case):
    site, client = case.site, Client()
    out = {}
    with fixed_now(DEFAULT_TIME):
        index = screen(client.get("/locations/"))
    out["list_links"] = main_links(site, index)
    out["list_text"] = main_chunks(site, index)
    out["locations"] = []
    for text, href in out["list_links"]:
        if not href.startswith("/locations/") or href.rstrip("/") == "/locations":
            continue
        item = {"url": href, "status_text": {}}
        for name in FIXED_TIMES:
            with fixed_now(name):
                chunks = main_chunks(site, screen(client.get(href)))
            item["hours"] = _hours(chunks)
            item["status_text"][name] = [c for c in chunks if "currently" in c]
        out["locations"].append(item)
    return out


SEARCH_TERMS = ["bread", "yeast", "anpan", "reykjavik", "zzzqqq", ""]


def observe_search(case):
    site, client = case.site, Client()
    out = {}
    with fixed_now(DEFAULT_TIME):
        r = client.get("/search?q=bread")
        out["no_slash"] = {"status": r.status_code, "goes_to": r.get("Location")}
        out["terms"] = {}
        for term in SEARCH_TERMS:
            r = client.get("/search/", {"q": term})
            s = screen(r)
            out["terms"][term] = {"status": r.status_code, "title": s.page_title,
                                  "text": main_chunks(site, s), "links": main_links(site, s)}
    return out


CONTACT_INPUT = {"subject": "Test subject", "your_name": "Tester", "your_email": "tester@example.com",
                 "purpose": "Question", "body": "Hello bakery"}


def observe_contact(case):
    from django.core import mail

    site, client = case.site, Client()
    Submission = apps.get_model("wagtailforms", "FormSubmission")
    out = {}
    with fixed_now(DEFAULT_TIME):
        form = screen(client.get("/contact-us/"))
        out["form_labels"] = form.labels
        # 머리의 검색 칸(q)은 문의 폼이 아니라 뺀다.
        out["form_fields"] = [f for f in form.fields if f.get("name") not in ("csrfmiddlewaretoken", "q")]
        before = Submission.objects.count()
        mail.outbox = []
        r = client.post("/contact-us/", CONTACT_INPUT, follow=True)
        s = screen(r)
        out["after_send"] = {"status": r.status_code, "chain": [[u, c] for u, c in r.redirect_chain],
                             "title": s.page_title, "text": main_chunks(site, s)}
        latest = Submission.objects.order_by("-id").first()
        data = latest.form_data
        if isinstance(data, str):
            data = json.loads(data)
        out["submission"] = {"added": Submission.objects.count() - before, "form_data": data}
        out["mail"] = [{"to": m.to, "from": m.from_email, "subject": m.subject, "body": m.body}
                       for m in mail.outbox]
    return out


def observe_api(case):
    client = Client()
    out = {"list": {}, "detail": {}}
    with fixed_now(DEFAULT_TIME):
        ids = []
        for query in ("", "?offset=20"):
            r = client.get("/api/v2/pages/" + query)
            body = r.json()
            out["list"][query or "first"] = {"status": r.status_code, "body": body}
            ids += [item["id"] for item in body["items"]]
        for pk in ids:
            r = client.get(f"/api/v2/pages/{pk}/")
            out["detail"][str(pk)] = {"status": r.status_code, "body": r.json()}
    return out


# ---------------------------------------------------------------- 데이터(SQL 표)
PAGE_COLUMNS = ["p.id", "p.path", "p.depth", "p.numchild", "p.title", "p.draft_title", "p.slug", "p.live",
                "p.has_unpublished_changes", "p.url_path", "p.seo_title", "p.show_in_menus",
                "p.search_description", "p.first_published_at", "p.last_published_at", "p.owner_id",
                "ct.app_label", "ct.model"]
IMAGE_COLUMNS = ["id", "title", "file", "width", "height", "focal_point_x", "focal_point_y",
                 "focal_point_width", "focal_point_height", "collection_id", "file_size", "file_hash",
                 "created_at"]
APP_PREFIXES = ("base_", "blog_", "breads_", "locations_")


def _rows(sql):
    with connection.cursor() as cur:
        cur.execute(sql)
        names = [c[0] for c in cur.description]
        return [dict(zip(names, (_cell(v) for v in row))) for row in cur.fetchall()]


def _drop_block_ids(value):
    """본문(StreamField) 블록의 `id`를 뺀다.

    픽스처의 본문 블록에는 id가 없어서, 데이터를 넣을 때마다 무작위 UUID가 새로 붙는다
    (원본에서 두 번 받아 확인). 원본 출력에서도 매번 달라지는 값이라 기대값에 넣지 않는다.
    """
    if isinstance(value, list):
        return [_drop_block_ids(v) for v in value]
    if isinstance(value, dict):
        keys = set(value)
        return {k: _drop_block_ids(v) for k, v in value.items()
                if not (k == "id" and {"type", "value"} <= keys)}
    return value


def _cell(value):
    if isinstance(value, str) and value[:1] in "[{":
        try:
            return _drop_block_ids(json.loads(value))
        except ValueError:
            return value
    if isinstance(value, (_dt.datetime, _dt.date, _dt.time)):
        return value.isoformat()
    return value


def observe_data(case):
    out = {}
    out["pages"] = _rows(
        "SELECT " + ", ".join(PAGE_COLUMNS) + " FROM wagtailcore_page p "
        "JOIN django_content_type ct ON ct.id = p.content_type_id ORDER BY p.path")
    out["images"] = _rows("SELECT " + ", ".join(IMAGE_COLUMNS) + " FROM wagtailimages_image ORDER BY id")
    out["tags"] = _rows("SELECT id, name, slug FROM taggit_tag ORDER BY id")
    out["sites"] = _rows("SELECT hostname, port, site_name, root_page_id, is_default_site FROM wagtailcore_site")
    tables = sorted(t for t in connection.introspection.table_names() if t.startswith(APP_PREFIXES))
    out["app_tables"] = {t: _rows(f'SELECT * FROM "{t}" ORDER BY 1') for t in tables}
    return out


OBSERVERS = {
    "menu": observe_menu,
    "blog": observe_blog,
    "breads": observe_breads,
    "locations": observe_locations,
    "search": observe_search,
    "contact": observe_contact,
    "api": observe_api,
    "data": observe_data,
}
