"""Sleek notebooks with the note column on the LEFT (every notebook made since 2026-10-29), and slides that stand upright.

Before this, Riffle knew only the column on the right, the layout of September: 25 of 27 real notebooks were read as plain
PDFs, so the text of the column took part in the matching and handwriting on it was not noticed.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pymupdf

from riffle.alignment import estimate_alignment, ink_box
from riffle.page_match import match_pages
from riffle.review import review
from riffle.sdocx_ink import read_ink_strokes
from riffle.sdocx_transfer import inspect_transfer, preview_transfer, transfer_handwriting
from riffle.sleek_notes import is_notes_document, lecture_key, original_box, page_layout
from tests.test_page_match import SEEDS, make_document
from tests.test_sleek_notes import PANEL, make_sleek_notes
from tests.test_sleek_update import CANVAS_WIDTH, notes_pdf, notes_sdocx, saved_pages, stroke

LONG = "\n".join(f"brand new explanation line {n}" for n in range(12))


class LayoutTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.slides = make_document(self.root / "slides.pdf", SEEDS[:6])

    def test_the_slide_is_found_right_of_the_column(self):
        notes = self.root / "notes.pdf"
        notes_pdf(self.slides, notes, {1: 2}, front=True, cover=True, heights={(2, 0): 700.0}, side="left")
        with pymupdf.open(self.slides) as slides, pymupdf.open(notes) as document:
            size = slides[0].rect
            self.assertTrue(is_notes_document(document))
            self.assertIsNone(page_layout(document[0]))                 # the cover has no column
            self.assertIsNone(page_layout(document[1]).lecture)         # the front page has no slide
            for index in range(2, document.page_count):
                layout = page_layout(document[index])
                for value, want in zip(layout.lecture, (PANEL, 0, PANEL + size.width, size.height)):
                    self.assertAlmostEqual(value, want, delta=0.5)
                self.assertEqual((layout.panel_left, round(layout.panel_right)), (0.0, round(PANEL)))
            self.assertEqual(lecture_key(document[3]), lecture_key(document[4]))
            self.assertNotEqual(lecture_key(document[2]), lecture_key(document[3]))

    def test_a_plain_page_with_a_coloured_bar_on_the_left_is_no_notebook(self):
        with pymupdf.open() as document:
            for _ in range(3):
                page = document.new_page(width=960, height=540)
                page.draw_rect(pymupdf.Rect(0, 0, 400, 540), fill=(0.1, 0.2, 0.5), color=None)
                page.insert_text((500, 100), "slide", fontsize=30)
            self.assertFalse(is_notes_document(document))
            self.assertIsNone(original_box(document[0]))

    def test_slides_match_whatever_side_and_shape(self):
        for size in ((720, 540), (960, 540), (595, 842), (595.32, 841.92), (612, 792)):
            slides = self.root / "sized.pdf"
            with pymupdf.open() as document:
                for number, label in enumerate("ABCD"):
                    page = document.new_page(width=size[0], height=size[1])
                    page.insert_text((60, 90), f"{label} " * 5, fontsize=30)
                    page.insert_text((60, 150 + 60 * number), "text of the page " * 2, fontsize=20)
                document.save(slides)
            for side in ("left", "right"):
                with self.subTest(size=size, side=side):
                    notes = self.root / "notes.pdf"
                    make_sleek_notes(slides, notes, side=side)
                    with pymupdf.open(slides) as source, pymupdf.open(notes) as target:
                        plain, inside = ink_box(source[0]), ink_box(target[0])
                        shift = PANEL if side == "left" else 0.0
                        self.assertAlmostEqual(inside.x0 - shift, plain.x0, delta=2)
                        self.assertAlmostEqual(inside.x1 - shift, plain.x1, delta=2)
                        result = match_pages(source, target)
                        self.assertEqual(result.source_to_target(), {index: index for index in range(4)})
                        self.assertEqual(result.uncertain, ())
                        alignment = estimate_alignment(source, target)
                    self.assertAlmostEqual(alignment.scale, 1.0, delta=0.005)
                    self.assertAlmostEqual(alignment.offset_x, -shift, delta=3)
                    self.assertFalse(alignment.requires_confirmation)


class EdgeTests(unittest.TestCase):
    def test_a_tinted_slide_keeps_its_content_box(self):
        """A slide whose paper is not white: neither edge of the slide may count as content."""
        with tempfile.TemporaryDirectory() as folder:
            slides, notes = Path(folder) / "slides.pdf", Path(folder) / "notes.pdf"
            for size in ((720, 540), (595.32, 841.92)):
                with pymupdf.open() as document:
                    page = document.new_page(width=size[0], height=size[1])
                    page.draw_rect(page.rect, fill=(0.85, 0.9, 0.95), color=None)
                    page.insert_text((60, 90), "tinted paper", fontsize=30)
                    document.save(slides)
                for side in ("left", "right"):
                    with self.subTest(size=size, side=side):
                        make_sleek_notes(slides, notes, side=side)
                        with pymupdf.open(notes) as document:
                            for resolution in (500, 1200):
                                box = ink_box(document[0], resolution)
                                self.assertLess(box.width, 250)


class TransferTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.slides = make_document(self.root / "slides.pdf", SEEDS[:4])
        with pymupdf.open(self.slides) as slides:
            self.width = slides[0].rect.width
        self.density = CANVAS_WIDTH / (self.width + PANEL)
        self.old_pdf, self.new_pdf = self.root / "old.pdf", self.root / "new.pdf"
        self.source, self.output = self.root / "old.sdocx", self.root / "result.sdocx"

    def px(self, x_pt: float, y_pt: float) -> tuple[float, float]:
        return x_pt * self.density, y_pt * self.density

    def boxes(self, page: int, density: float | None = None) -> list[tuple[float, ...]]:
        """Where the saved strokes of a page lie, in points."""
        density = density or self.density
        return [(min(x for x, _y in item.points) / density, min(y for _x, y in item.points) / density,
                 max(x for x, _y in item.points) / density, max(y for _x, y in item.points) / density)
                for item in read_ink_strokes(saved_pages(self.output)[page])[2]]

    def near(self, box, x: float, y: float, delta: float = 1.5):
        self.assertAlmostEqual(box[0], x, delta=delta)
        self.assertAlmostEqual(box[1], y, delta=delta)

    def test_from_slides_to_a_notebook_the_ink_stays_on_the_slide(self):
        density = CANVAS_WIDTH / self.width
        notes_sdocx(self.source, self.slides, {2: [stroke(40 * density, 100 * density)]})
        notes_pdf(self.slides, self.new_pdf, {1: 2}, front=True, cover=True, side="left")
        inspection = inspect_transfer(self.source, self.new_pdf)
        self.assertEqual(review(inspection.as_dict())["items"], [])
        transfer_handwriting(self.source, self.new_pdf, self.output)
        self.near(self.boxes(5)[0], PANEL + 40, 100)            # cover, front, 1, 2, 2', then page 3

    def test_an_old_notebook_with_the_column_on_the_right(self):
        """The usual update of a notebook made in September: slide and column change places."""
        notes_pdf(self.slides, self.old_pdf, {})
        notes_pdf(self.slides, self.new_pdf, {}, cover=True, side="left", texts={(2, 0): LONG})
        notes_sdocx(self.source, self.old_pdf, {
            1: [stroke(*self.px(40, 100)), stroke(*self.px(self.width + 60, 200))],
            2: [stroke(*self.px(self.width + 60, 62))],         # the new edition has text here
        })
        inspection = inspect_transfer(self.source, self.new_pdf)
        self.assertEqual(inspection.notes_mode, "notes")
        self.assertEqual(review(inspection.as_dict())["items"], [])
        self.assertFalse(inspection.alignment.requires_confirmation)
        transfer_handwriting(self.source, self.new_pdf, self.output)
        on_slide, on_column = sorted(self.boxes(2), reverse=True)
        self.near(on_slide, PANEL + 40, 100)
        self.near(on_column, 60, 200, delta=3)                  # the same place of the column
        (moved,) = self.boxes(3)
        self.assertLess(moved[2], PANEL)
        with pymupdf.open(self.new_pdf) as document:
            for x0, y0, x1, y1, *_rest in document[3].get_text("words"):
                self.assertFalse(x0 < moved[2] and moved[0] < x1 and y0 < moved[3] and moved[1] < y1)
        self.assertEqual(preview_transfer(self.source, self.new_pdf, 2, inspection)[3], 2)

    def test_a_note_beside_the_same_text_keeps_its_place_across_the_sides(self):
        notes_pdf(self.slides, self.old_pdf, {}, texts={(1, 0): "underlined words here"})
        notes_pdf(self.slides, self.new_pdf, {}, texts={(1, 0): "underlined words here"}, side="left")
        x, y = self.px(self.width + 28, 41)                     # an underline of the first line of the column
        notes_sdocx(self.source, self.old_pdf, {1: [[(x, y), (x + 60, y + 1), (x + 120, y)]]})
        inspect_transfer(self.source, self.new_pdf)
        transfer_handwriting(self.source, self.new_pdf, self.output)
        self.near(self.boxes(1)[0], 28, 41)

    def test_left_to_left_with_other_repeats(self):
        notes_pdf(self.slides, self.old_pdf, {1: 3}, cover=True, side="left")       # cover 1 2 2' 2'' 3 4
        notes_pdf(self.slides, self.new_pdf, {1: 2}, cover=True, side="left", texts={(3, 0): LONG})
        notes_sdocx(self.source, self.old_pdf, {
            2: [stroke(*self.px(PANEL + 40, 100))],
            4: [stroke(*self.px(PANEL + 80, 140))],
            6: [stroke(*self.px(60, 62)), stroke(*self.px(PANEL + 30, 60))],
        })
        inspection = inspect_transfer(self.source, self.new_pdf)
        self.assertEqual(inspection.page_count, 6)
        self.assertEqual(review(inspection.as_dict())["items"], [])
        self.assertEqual(inspection.relocated_targets, (5,))
        transfer_handwriting(self.source, self.new_pdf, self.output)
        self.near(self.boxes(2)[0], PANEL + 40, 100)
        self.near(self.boxes(3)[0], PANEL + 80, 140)
        on_column, on_slide = sorted(self.boxes(5))
        self.near(on_slide, PANEL + 30, 60)
        self.assertLess(on_column[2], PANEL)

    def test_front_pages_behind_a_cover_are_paired(self):
        notes_pdf(self.slides, self.old_pdf, {}, front=True, cover=True, side="left")
        notes_pdf(self.slides, self.new_pdf, {}, front=True, fronts=2, cover=True, side="left",
                  texts={(-1, 0): LONG, (-1, 1): LONG})
        notes_sdocx(self.source, self.old_pdf, {1: [stroke(*self.px(60, 300))]})
        inspection = inspect_transfer(self.source, self.new_pdf)
        pairs = inspection.match.source_to_target()
        self.assertEqual(pairs, {0: 0, 1: 1, 2: 3, 3: 4, 4: 5, 5: 6})
        self.assertEqual(review(inspection.as_dict())["items"], [])

    def test_ink_on_the_column_asks_when_the_new_pdf_has_none(self):
        notes_pdf(self.slides, self.old_pdf, {}, side="left")
        notes_sdocx(self.source, self.old_pdf, {
            1: [stroke(*self.px(60, 100))], 2: [stroke(*self.px(PANEL + 40, 100))]})
        inspection = inspect_transfer(self.source, self.slides)
        self.assertEqual(inspection.panel_ink_sources, (1,))
        self.assertEqual([item["reason"] for item in review(inspection.as_dict())["items"]], ["panel_ink"])
        transfer_handwriting(self.source, self.slides, self.output)
        width, height, strokes = read_ink_strokes(saved_pages(self.output)[1])
        self.assertTrue(all(0 <= x <= width and 0 <= y <= height for x, y in strokes[0].points))
        self.near(self.boxes(2, CANVAS_WIDTH / self.width)[0], 40, 100)

    def test_ink_below_a_grown_slide(self):
        with pymupdf.open(self.slides) as slides:
            tall = slides[0].rect.height * 1.4
        notes_pdf(self.slides, self.old_pdf, {}, side="left", heights={(1, 0): tall})
        notes_pdf(self.slides, self.new_pdf, {}, side="left")
        notes_sdocx(self.source, self.old_pdf, {1: [stroke(*self.px(PANEL + 60, tall - 30))]})
        self.assertEqual(review(inspect_transfer(self.source, self.new_pdf).as_dict())["items"], [])
        transfer_handwriting(self.source, self.new_pdf, self.output)
        self.assertLess(self.boxes(1)[0][3], tall / 1.4)


if __name__ == "__main__":
    unittest.main()
