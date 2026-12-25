"""The first screen and joining documents, clicked through in a real browser (headless Edge) with files made here.

Pure rules of the screen are tested with node (web/src/*.test.ts). This file covers what only shows once the screen, the
server, and focus work together: text left in a field, a file taken away again, a removed document put back.
"""
from __future__ import annotations

import socket
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import pymupdf

from tests.test_notewise_transfer import _make_notewise, _make_pdf

try:
    from playwright.sync_api import Error as BrowserError
    from playwright.sync_api import expect, sync_playwright
except ImportError:
    sync_playwright = None


def make_pdf(path: Path, pages: int) -> Path:
    with pymupdf.open() as document:
        for index in range(pages):
            document.new_page(width=300, height=200).insert_text((40, 80), f"{path.stem} {index + 1}", fontsize=24)
        document.save(path)
    return path


@unittest.skipUnless(sync_playwright, "playwright is not installed (requirements-dev.txt)")
class ScreenFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import uvicorn

        from riffle.web import app

        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        try:
            cls.browser = cls.playwright.chromium.launch(channel="msedge")
        except BrowserError as exc:
            raise unittest.SkipTest(f"Edge did not start: {exc}")
        cls.addClassCleanup(cls.browser.close)

        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        cls.url = f"http://127.0.0.1:{listener.getsockname()[1]}/"
        cls.server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
        thread = threading.Thread(target=cls.server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()

        def stop():
            cls.server.should_exit = True
            thread.join(timeout=10)

        cls.addClassCleanup(stop)
        deadline = time.monotonic() + 10
        while not cls.server.started and time.monotonic() < deadline:
            time.sleep(0.02)

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.open()

    def open(self, width: int = 1280, height: int = 900):
        context = self.browser.new_context(viewport={"width": width, "height": height})
        self.addCleanup(context.close)
        self.page = context.new_page()
        self.page.set_default_timeout(10_000)
        errors: list[str] = []
        self.page.on("pageerror", lambda error: errors.append(str(error)))
        self.addCleanup(lambda: self.assertEqual(errors, []))
        self.page.goto(self.url)

    def drop(self, *paths: Path):
        """Hand files over the way the file picker does (the same function receives dropped files)."""
        self.page.locator("input[type=file]").set_input_files([str(path) for path in paths])

    def join(self, *paths: Path):
        self.drop(*paths)
        expect(self.page.get_by_text("문서 합치기 ·")).to_be_visible()

    def labels(self) -> list[str]:
        return self.page.locator(".merge-strip").last.locator(".tile-label").all_inner_texts()

    # --- first screen ------------------------------------------------------------------------------

    def test_a_file_dropped_by_mistake_can_be_taken_away_and_the_job_starts(self):
        wrong, right = make_pdf(self.root / "wrong.pdf", 1), self.root / "right.pdf"
        _make_pdf(right, "same text")
        note = self.root / "old.notewise"
        _make_notewise(note, right)

        self.drop(wrong)
        expect(self.page.locator(".chip")).to_have_count(1)
        self.drop(note, right)
        # Nothing that was dropped is thrown away, and the message says what is in the way.
        expect(self.page.locator(".chip")).to_have_count(3)
        expect(self.page.locator(".message.error")).to_contain_text("PDF가 2개")

        self.page.get_by_role("button", name="wrong.pdf 치우기").click()
        expect(self.page.get_by_text("필기 옮기기", exact=True)).to_be_visible()
        expect(self.page.locator(".files")).to_contain_text("right.pdf")
        expect(self.page.locator(".headline")).to_be_visible()

    def test_taking_the_only_file_away_returns_to_the_empty_screen(self):
        self.drop(make_pdf(self.root / "wrong.pdf", 1))
        self.page.get_by_role("button", name="wrong.pdf 치우기").click()
        expect(self.page.locator(".chip")).to_have_count(0)
        expect(self.page.locator(".message")).to_have_count(0)
        self.join(make_pdf(self.root / "a.pdf", 1), make_pdf(self.root / "b.pdf", 1))
        expect(self.page.locator(".doc")).to_have_count(2)

    def test_a_file_over_the_limit_is_refused_with_the_reason(self):
        with patch("riffle.web.MAX_UPLOAD_BYTES", 10):
            self.drop(make_pdf(self.root / "a.pdf", 1), make_pdf(self.root / "b.pdf", 1))
            expect(self.page.locator(".message.error")).to_contain_text("MB")

    # --- joining documents -------------------------------------------------------------------------

    def test_text_typed_in_the_range_field_stays_when_it_is_wrong(self):
        self.join(make_pdf(self.root / "a.pdf", 5), make_pdf(self.root / "b.pdf", 2))
        field = self.page.get_by_label("a.pdf 쪽 범위")
        field.fill("1-3, 9")
        field.press("Enter")
        expect(self.page.locator(".doc .message.error")).to_be_visible()
        expect(field).to_have_value("1-3, 9")
        expect(self.page.get_by_text("결과 7쪽")).to_be_visible()

        field.fill("1-3, 5")
        field.press("Enter")
        expect(self.page.locator(".doc .message.error")).to_have_count(0)
        expect(self.page.get_by_text("결과 6쪽")).to_be_visible()

        # Choosing pages by hand after a mistake is an answer too: the field follows the choice again.
        field.fill("77")
        field.press("Enter")
        expect(self.page.locator(".doc .message.error")).to_be_visible()
        self.page.locator(".doc").first.locator(".tile-face").nth(3).click()
        expect(self.page.locator(".doc .message.error")).to_have_count(0)
        expect(field).to_have_value("전체")

    def test_document_numbers_of_the_result_line_stand_in_the_list(self):
        self.join(make_pdf(self.root / "a.pdf", 1), make_pdf(self.root / "b.pdf", 1), make_pdf(self.root / "c.pdf", 1))
        heads = self.page.locator(".doc-head")
        self.assertEqual(self.labels(), ["1번 문서 1쪽", "2번 문서 1쪽", "3번 문서 1쪽"])
        for index, name in enumerate(("a.pdf", "b.pdf", "c.pdf")):
            expect(heads.nth(index)).to_contain_text(f"{index + 1}번 문서")
            expect(heads.nth(index)).to_contain_text(name)

    def test_a_removed_document_can_be_put_back_with_its_pages_and_order(self):
        self.join(make_pdf(self.root / "a.pdf", 2), make_pdf(self.root / "b.pdf", 2), make_pdf(self.root / "c.pdf", 1))
        self.page.locator(".merge-strip").last.get_by_label("앞으로").nth(3).click()      # b 2쪽 before b 1쪽
        self.page.locator(".merge-strip").last.get_by_label("앞으로").nth(2).click()      # and before a 2쪽
        before = self.labels()
        self.assertEqual(before[1], "2번 문서 2쪽")

        self.page.get_by_role("button", name="b.pdf 빼기").click()
        expect(self.page.locator(".doc")).to_have_count(2)
        self.assertEqual(self.labels(), ["1번 문서 1쪽", "1번 문서 2쪽", "2번 문서 1쪽"])
        self.page.get_by_role("button", name="되돌리기", exact=True).click()
        expect(self.page.locator(".doc")).to_have_count(3)
        self.assertEqual(self.labels(), before)

        with self.page.expect_download() as download:
            self.page.get_by_role("button", name="PDF로 저장").click()
        with pymupdf.open(download.value.path()) as saved:
            self.assertEqual([page.get_text().strip() for page in saved], ["a 1", "b 2", "a 2", "b 1", "c 1"])

        # Removing after a save takes the "saved" line away: it would speak of a file that no longer matches.
        expect(self.page.locator(".saved")).to_be_visible()
        self.page.get_by_role("button", name="c.pdf 빼기").click()
        expect(self.page.locator(".saved")).to_have_count(0)

    def test_a_removed_document_stays_away_when_another_one_is_added(self):
        a, b, c = (make_pdf(self.root / f"{name}.pdf", 1) for name in "abc")
        self.join(a, b)
        self.page.get_by_role("button", name="b.pdf 빼기").click()
        self.drop(c)
        expect(self.page.locator(".doc")).to_have_count(2)
        expect(self.page.locator(".doc-name")).to_have_text(["a.pdf", "c.pdf"])

    def test_move_buttons_are_large_enough_for_a_finger_on_a_narrow_screen(self):
        self.open(390, 844)
        self.join(make_pdf(self.root / "a.pdf", 2), make_pdf(self.root / "b.pdf", 2))
        for name in ("앞으로", "뒤로"):
            box = self.page.get_by_label(name).first.bounding_box()
            self.assertGreaterEqual(min(box["width"], box["height"]), 44, (name, box))


if __name__ == "__main__":
    unittest.main()
