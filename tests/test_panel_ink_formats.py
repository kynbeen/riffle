"""Handwriting on the note column of an old Sleek notebook, moved to a PDF without that column: the person is asked, also for
Notewise and Goodnotes originals (backlog B25). Samsung Notes: tests/test_sleek_notes.py.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from riffle import pdf as pymupdf
from riffle.handwriting_transfer import inspect_transfer
from riffle.review import review
from tests import test_notewise_transfer as notewise
from tests.test_goodnotes_transfer import FIXTURE
from tests.test_sleek_notes import PANEL, make_sleek_notes

STROKE_RIGHT = 100.0    # the stroke of test_notewise_transfer reaches from 20 to 100


class PanelInkTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def notebook(self, width: float, height: float, pages: int) -> tuple[Path, Path]:
        slides, notes = self.root / "slides.pdf", self.root / "notes.pdf"
        with pymupdf.open() as document:
            for label in "ABC"[:pages]:
                page = document.new_page(width=width, height=height)
                page.insert_text((width * .1, height * .3), label * 3, fontsize=height * .1)
            document.save(slides)
        make_sleek_notes(slides, notes)
        return slides, notes

    def check(self, source: Path, target: Path, asked: tuple[int, ...]):
        inspection = inspect_transfer(source, target)
        self.assertEqual(inspection.panel_ink_sources, asked)
        payload = inspection.as_dict()
        slots = {slot["source_index"]: slot["confirmed"] for slot in payload["plan"]["slots"]}
        self.assertEqual([index for index, confirmed in slots.items() if not confirmed], list(asked))
        reasons = [item["reason"] for item in review(payload)["items"]]
        self.assertEqual(reasons, ["panel_ink"] * len(asked))

    def notewise_file(self, on_column: bool) -> tuple[Path, Path]:
        slides, notes = self.notebook(960, 540, 2)
        wide = 960 + PANEL
        # The canvas shows the whole wide page. The stroke stays where it is; the canvas size decides what lies under it.
        x = (960 + PANEL / 2 if on_column else 700) / wide
        canvas = (round(STROKE_RIGHT / x), round(STROKE_RIGHT / x * 540 / wide))
        path = self.root / "old.notewise"
        notewise._make_notewise(path, notes, pages=2, canvas=canvas)
        return path, slides

    def goodnotes_file(self, on_column: bool) -> tuple[Path, Path]:
        # The strokes of the real export reach from 7% to 91% of the page width.
        width = 960.0 if on_column else 6400.0
        slides, notes = self.notebook(width, width * 9 / 16, 1)
        path = self.root / "old.goodnotes"
        with ZipFile(FIXTURE) as real, ZipFile(path, "w") as archive:
            for member in real.infolist():
                data = real.read(member)
                archive.writestr(member, notes.read_bytes() if data.startswith(b"%PDF-") else data)
        return path, slides

    def test_notewise_on_the_note_column(self):
        self.check(*self.notewise_file(True), (0, 1))

    def test_notewise_on_the_slide(self):
        self.check(*self.notewise_file(False), ())

    def test_goodnotes_on_the_note_column(self):
        self.check(*self.goodnotes_file(True), (0,))

    def test_goodnotes_on_the_slide(self):
        self.check(*self.goodnotes_file(False), ())


if __name__ == "__main__":
    unittest.main()
