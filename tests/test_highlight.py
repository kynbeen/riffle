"""Pages with new highlighter find their old page again (riffle/highlight.py; backlog B24)."""
from __future__ import annotations

import random
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from riffle import pdf as pymupdf
from riffle.highlight import clean_fingerprint, pair_highlighted, without_highlighter
from riffle.page_match import MatchResult, PageFingerprint, PagePair, distance, fingerprint, match_pages
from riffle.reorder import Reorder, pair_reordered
from riffle.transfer_plan import plan_transfer
from tests.test_sleek_update import notes_pdf

WIDTH, HEIGHT = 720.0, 405.0
YELLOW, GREEN, PINK = (1, 0.92, 0.23), (0, 1, 0), (1, 0.41, 0.71)


def lecture(path: Path, pages: list[int], painted: dict[int, tuple] | None = None) -> Path:
    """Slides of text. A page is known by its seed; ``painted`` gives the seeds whose text is highlighted, and the colour."""
    with pymupdf.open() as document:
        for seed in pages:
            page = document.new_page(width=WIDTH, height=HEIGHT)
            rng = random.Random(seed)
            # A small title and page number in the corners keep the ink box alike, as on real slides.
            page.insert_text((40, 30), f"{seed}.", fontsize=10)
            page.insert_text((WIDTH - 60, HEIGHT - 20), "p.", fontsize=10)
            lines = []
            for cell in rng.sample(range(24), 9):               # a place on a grid of 3 columns and 8 rows
                left, y = 40 + cell % 3 * 220, 70 + cell // 3 * 40
                page.insert_text((left, y), "glomerulus filtration", fontsize=rng.choice((11, 16)))
                lines.append(pymupdf.Rect(left, y - 15, left + 170, y + 6))
            for rect in lines[::2] if seed in (painted or {}) else []:          # some lines, as people do
                mark = page.add_highlight_annot(rect)
                mark.set_colors(stroke=painted[seed])
                mark.update()
        document.bake()             # the highlighter becomes part of the page, as in an exported lecture
        document.save(path)
    return path


class CleanPrintTests(unittest.TestCase):
    def test_light_colours_become_paper_and_ink_stays(self):
        def after(colour):
            return without_highlighter(Image.new("RGB", (1, 1), colour)).getpixel((0, 0))

        for highlighter in ((255, 255, 0), (0, 255, 0), (0, 255, 255), (255, 105, 180), (255, 153, 0), (204, 153, 255)):
            self.assertEqual(after(highlighter), 255, highlighter)
        self.assertEqual(after((0, 0, 0)), 0)
        self.assertEqual(after((120, 120, 120)), 120)
        self.assertLess(after((255, 0, 0)), 90)         # red and blue writing is ink
        self.assertLess(after((0, 0, 255)), 40)
        self.assertEqual(after((128, 128, 0)), 128)     # the grey edge of a letter under yellow is what it is on paper

    def test_the_print_of_a_page_does_not_change_with_highlighter(self):
        with tempfile.TemporaryDirectory() as folder:
            plain = lecture(Path(folder) / "a.pdf", [3])
            for colour in (YELLOW, GREEN, PINK):
                painted = lecture(Path(folder) / "b.pdf", [3], {3: colour})
                with pymupdf.open(plain) as old, pymupdf.open(painted) as new:
                    self.assertGreater(distance(fingerprint(old[0]), fingerprint(new[0])), 0.1)
                    self.assertLess(distance(clean_fingerprint(old[0]), clean_fingerprint(new[0])), 0.02)

    def test_a_page_with_only_light_colours_has_no_print(self):
        with pymupdf.open() as document:
            page = document.new_page(width=WIDTH, height=HEIGHT)
            page.draw_rect(pymupdf.Rect(100, 100, 400, 300), fill=YELLOW, color=None)
            self.assertFalse(fingerprint(page).blank)
            self.assertTrue(clean_fingerprint(page).blank)


class PlanTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.old = lecture(self.root / "old.pdf", list(range(8)))

    def plan(self, target: Path, old: Path | None = None):
        return plan_transfer((old or self.old).read_bytes(), target)

    def open_pairs(self, target: Path) -> int:
        """Pages the matching without the highlighter step leaves to the person."""
        with pymupdf.open(self.old) as source, pymupdf.open(target) as new:
            match = match_pages(source, new)
        return len(match.uncertain) + len(match.source_only)

    def test_highlighted_pages_need_no_card(self):
        new = lecture(self.root / "new.pdf", list(range(8)), {2: PINK, 4: GREEN, 5: PINK, 6: GREEN})
        self.assertGreater(self.open_pairs(new), 0)
        planned = self.plan(new)
        self.assertEqual(planned.match.source_to_target(), {index: index for index in range(8)})
        self.assertEqual(planned.match.uncertain, ())
        self.assertEqual(planned.reorder.moved, ())                 # highlighter does not move a page

    def test_a_highlighted_page_that_also_moved_is_found_and_named(self):
        order = [0, 1, 3, 4, 5, 6, 2, 7]
        planned = self.plan(lecture(self.root / "new.pdf", order, {2: GREEN, 5: PINK}))
        self.assertEqual(planned.match.source_to_target(), {old: new for new, old in enumerate(order)})
        self.assertEqual(planned.match.uncertain, ())
        self.assertEqual(planned.reorder.moved, (2,))

    def test_a_new_highlighted_page_does_not_take_a_removed_one(self):
        planned = self.plan(lecture(self.root / "new.pdf", [0, 1, 2, 30, 4, 5, 6, 7], {30: GREEN, 5: GREEN}))
        pair = next(pair for pair in planned.match.pairs if pair.source_index == 3)
        self.assertFalse(pair.matched and pair.confident)
        self.assertEqual(planned.match.source_to_target()[5], 5)

    def test_a_sleek_notebook_from_highlighted_slides(self):
        slides = lecture(self.root / "slides.pdf", list(range(8)), {2: PINK, 4: GREEN, 5: PINK, 6: GREEN})
        notes_pdf(slides, self.root / "notes.pdf", {2: 2})
        match = self.plan(self.root / "notes.pdf").match
        self.assertEqual([pair.source_index for pair in match.matched_pairs], list(range(8)))
        self.assertEqual(match.uncertain, ())

    def test_the_engine_result_itself_is_unchanged(self):
        # Sleek calls match_pages directly and gets what it always got.
        new = lecture(self.root / "new.pdf", list(range(8)), {2: GREEN, 4: GREEN})
        with pymupdf.open(self.old) as source, pymupdf.open(new) as target:
            self.assertGreater(max(pair.distance for pair in match_pages(source, target).matched_pairs), 0.1)


def page(*pattern: float) -> PageFingerprint:
    return PageFingerprint(index=0, cells=tuple(pattern) * (16 // len(pattern)), aspect=1.0)


A, B, C = page(1, -1), page(1, 1, -1, -1), page(1, -1, -1, 1)
EMPTY = PageFingerprint(index=0, cells=(), aspect=1.0)


class RuleTests(unittest.TestCase):
    def step(self, match: MatchResult, old, new, clean_old, clean_new) -> Reorder:
        return pair_highlighted(pair_reordered(match, old, new), clean_old.__getitem__, clean_new.__getitem__)

    def test_two_pages_that_look_alike_stay_with_the_person(self):
        match = MatchResult((PagePair(0, None), PagePair(None, 0), PagePair(None, 1)))
        result = self.step(match, [A], [B, C], [A], [A, A])
        self.assertEqual(result.match, match)
        self.assertEqual(result.candidates, {0: 0})

    def test_empty_prints_never_make_a_pair(self):
        match = MatchResult((PagePair(0, None), PagePair(None, 0)))
        self.assertEqual(self.step(match, [A], [B], [EMPTY], [EMPTY]).match, match)

    def test_a_pair_that_is_doubtful_for_its_twin_is_not_settled(self):
        match = MatchResult((PagePair(0, 0, 0.0, 0.0), PagePair(1, None)))
        result = self.step(match, [A, A], [A], [A, B], [A])
        self.assertEqual([pair.confident for pair in result.match.matched_pairs], [False])

    def test_clean_prints_are_made_only_for_open_pages(self):
        asked = []
        match = MatchResult((PagePair(0, 0, 0.0, 0.5), PagePair(1, 1, 0.5, 0.0)))
        pair_highlighted(pair_reordered(match, [A, B], [A, C]), lambda index: asked.append(index) or B, lambda _index: B)
        self.assertEqual(asked, [1])


if __name__ == "__main__":
    unittest.main()
