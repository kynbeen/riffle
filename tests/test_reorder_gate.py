"""The pass conditions for a change of the page pairing (tools/reorder_gate.py), backlog B16 and B18."""
from __future__ import annotations

import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.reorder_gate import RIGHT, SILENT, answer, by_text, grade, handed, verdict  # noqa: E402


class VerdictTests(unittest.TestCase):
    BEFORE = {(0, 0, page): name for page, name in enumerate([RIGHT, RIGHT, "missed", "right (card)", "candidate"])}

    def after(self, **changed):
        return {**self.BEFORE, **{(0, 0, int(page[1:])): name for page, name in changed.items()}}

    def test_fewer_pages_for_the_person_and_nothing_lost_passes(self):
        self.assertEqual(verdict(self.BEFORE, self.after(p2=RIGHT)), [])

    def test_no_change_does_not_pass(self):
        self.assertEqual(len(verdict(self.BEFORE, self.BEFORE)), 1)

    def test_one_silent_mistake_refuses_however_much_is_gained(self):
        reasons = verdict(self.BEFORE, self.after(p2=SILENT, p3=RIGHT, p4=RIGHT))
        self.assertEqual(len(reasons), 1)
        self.assertIn("silent", reasons[0])

    def test_a_right_page_that_becomes_a_question_refuses(self):
        reasons = verdict(self.BEFORE, self.after(p0="right (card)", p2=RIGHT, p3=RIGHT, p4=RIGHT))
        self.assertEqual(len(reasons), 1)
        self.assertIn("no longer", reasons[0])

    def test_a_run_that_measured_less_does_not_pass(self):
        self.assertTrue(verdict(self.BEFORE, {(0, 0, 0): RIGHT}))
        self.assertTrue(verdict({}, {}))


class GradeTests(unittest.TestCase):
    def test_a_known_page(self):
        self.assertEqual(grade([4, False], None, 4, False), RIGHT)
        self.assertEqual(grade([4, True], None, 4, False), "right (card)")
        self.assertEqual(grade([5, False], None, 4, False), SILENT)
        self.assertEqual(grade([None, False], None, 4, False), SILENT)          # on a page of another document
        self.assertEqual(grade([5, True], None, 4, False), "wrong (card)")
        self.assertEqual(grade(None, [4], 4, False), "candidate")
        self.assertEqual(grade(None, [5], 4, False), "missed")

    def test_a_page_the_new_edition_no_longer_has(self):
        self.assertEqual(grade(None, None, 4, True), RIGHT)
        self.assertEqual(grade(None, [5], 4, True), "wrong candidate")
        self.assertEqual(grade([5, False], None, None, True), SILENT)

    def test_a_new_sure_pair_nobody_can_confirm_counts_as_silent(self):
        self.assertEqual(grade([5, False], None, None, False, reference=None), SILENT)
        self.assertEqual(grade([5, False], None, None, False, reference=[5, False]), "no answer")
        self.assertEqual(grade([5, True], None, None, False), "no answer")

    def test_only_questions_and_missed_pages_are_handed_to_the_person(self):
        self.assertEqual(handed({RIGHT: 5, SILENT: 2, "no answer": 3, "missed": 1, "candidate": 1}), 2)


class TextAnswerTests(unittest.TestCase):
    PAGES = [" ".join(f"{letter}{number}" for number in range(10)) for letter in "abcdefgh"]

    def test_only_clear_cases_get_an_answer(self):
        old = self.PAGES[:6]
        #      the same page | more words | a page of its own | the same page twice, so nobody can tell | the last page is gone
        new = [old[1], old[0] + " added words", self.PAGES[7], old[2], old[2], old[3], old[4]]
        truth, gone = by_text(old, new)
        self.assertEqual(truth, {0: 1, 1: 0, 3: 5, 4: 6})
        self.assertEqual(gone, [5])

    def test_pages_without_text_say_nothing(self):
        self.assertEqual(by_text(["", "two words"], ["", "two words"]), ({}, []))
        self.assertEqual(by_text(self.PAGES[:1], ["", ""]), ({}, []))


class SettingTests(unittest.TestCase):
    def test_a_tried_setting_does_not_stay_behind(self):
        from riffle import page_match, reorder
        page = (tuple([1.0, -1.0] * 8), 1.0)
        names = [dict(vars(module)) for module in (page_match, reorder)]
        tried = list(answer([page], [[page]], [None, {"page_match._UNCERTAIN_DISTANCE": .1, "page_match._GAP_COST": .3}]))
        self.assertEqual(tried, [[({0: [0, False]}, {})]] * 2)
        self.assertEqual([dict(vars(module)) for module in (page_match, reorder)], names)


class CheckTests(unittest.TestCase):
    """`check` on a repository of its own, with page prints made up here."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "repo"
        for part in ("riffle", "tools", "tests"):
            (self.root / part).mkdir(parents=True)
        for source in [*(ROOT / "riffle").glob("*.py"), ROOT / "tools/reorder_gate.py", ROOT / "tools/check_reorder.py",
                       ROOT / "tests/test_reorder_gate.py"]:
            shutil.copy(source, self.root / source.relative_to(ROOT))
        rng = random.Random(1)

        def page(near=None):
            cells = [rng.choice((-1.0, 1.0)) for _ in range(32)] * 8 if near is None else [value * .9 for value in near[0]]
            return cells, 1.0

        def block(pages):
            return {"cells": [cells for cells, _ in pages], "aspect": [aspect for _, aspect in pages]}

        pairs = []
        for _ in range(2):
            old = [page() for _ in range(14)]
            pairs.append({"old": block(old), "new": block([page(near) for near in old]),
                          "truth": [[at, at] for at in range(14)], "gone": []})
        data = Path(folder.name) / "data"
        data.mkdir()
        (data / "reorder-set.json").write_text(json.dumps({"pairs": pairs}), encoding="utf-8")
        self.env = {**os.environ, "RIFFLE_CASES_DIR": str(data / "cases")}
        self.git("init", "-q")
        self.git("add", ".")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "reference")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), "-c", "core.autocrlf=false", "-c", "core.hooksPath=", *args], check=True,
                       capture_output=True)

    def check(self):
        run = subprocess.run([sys.executable, "-B", "-X", "utf8", str(self.root / "tools/reorder_gate.py"), "check", "--against", "HEAD"],
                             capture_output=True, text=True, encoding="utf-8", env=self.env)
        self.assertEqual(run.stderr, "")
        return run.returncode, run.stdout

    def replace(self, name, old, new):
        path = self.root / name
        text = path.read_bytes().decode("utf-8")
        self.assertIn(old, text)
        path.write_bytes(text.replace(old, new, 1).encode("utf-8"))

    def test_a_change_of_the_conditions_gets_no_verdict(self):
        self.replace("tools/reorder_gate.py", "    if silent:\n" if b"\r\n" not in (self.root / "tools/reorder_gate.py").read_bytes()
                     else "    if silent:\r\n", "    if False:\n")
        code, said = self.check()
        self.assertEqual(code, 1)
        self.assertIn("the person decides", said)

    def test_a_careless_change_is_refused(self):
        # The change calls every pair sure and takes any page for a match.
        self.replace("riffle/reorder.py", "if best > _UNCERTAIN_DISTANCE:", "if best > 9:")
        self.replace("riffle/reorder.py", "if margin >= _UNCERTAIN_MARGIN:", "if True:")
        self.replace("riffle/page_match.py", "if self.distance is None or self.distance > _UNCERTAIN_DISTANCE:", "if False:")
        code, said = self.check()
        self.assertEqual(code, 1, said)
        self.assertIn("silent mistakes", said)

    def test_a_change_that_leaves_fewer_questions_passes(self):
        # The reference is made worse first, so that the untouched code is the better change.
        better = (self.root / "riffle/reorder.py").read_bytes()
        self.replace("riffle/reorder.py", "if best > _UNCERTAIN_DISTANCE:", "if True:")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-a", "-m", "worse reference")
        (self.root / "riffle/reorder.py").write_bytes(better)
        code, said = self.check()
        self.assertEqual(code, 0, said)
        self.assertIn("PASSED", said)


if __name__ == "__main__":
    unittest.main()
