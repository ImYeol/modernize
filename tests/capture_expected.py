"""원본에서 기대값을 받아 파일로 쓴다. 테스트가 아니다(이름이 test*.py가 아니라 `manage.py test`가 찾지 않는다).

원본(태그 legacy-start, Python 3.10 · Wagtail 2.16의 .venv)에서 한 번만 돌렸다:

    .venv/bin/python manage.py test tests.capture_expected

- 쓰는 곳은 환경 변수 CAPTURE_DIR(없으면 tests/expected/)이다.
- 이미 있는 파일은 덮어쓰지 않고 실패한다. 기대값은 사람이 정한 뒤로 고치지 않는다(CLAUDE.md).
"""
import json
import os

from .support import EXPECTED_DIR, OBSERVERS, SiteTestCase, normalise


class CaptureExpected(SiteTestCase):
    def test_capture(self):
        target = os.environ.get("CAPTURE_DIR", EXPECTED_DIR)
        os.makedirs(target, exist_ok=True)
        for name, observe in OBSERVERS.items():
            path = os.path.join(target, name + ".json")
            if os.path.exists(path):
                self.fail(f"{path} 가 이미 있다. 기대값은 덮어쓰지 않는다.")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(normalise(observe(self)), f, ensure_ascii=False, indent=1)
                f.write("\n")
