r"""Judges a change of the page pairing before anybody merges it, and searches better threshold values (backlog B16, B18).

    python tools/reorder_gate.py collect "<old note or PDF>|<new PDF>" [...]   # once: page prints of real editions
    python tools/reorder_gate.py check [--against origin/main]                 # does this checkout pass? exit code 0 = yes
    python tools/reorder_gate.py grid [engine | same]                          # tries every combination of the thresholds

**The person merges.** PASSED means that the change is worth asking for, not that it may go in: how handwriting finds its page
changes only after the person said yes (backlog B17). Push the change to a branch and add an item that asks.

No model takes part. Whoever changes ``riffle/reorder.py`` or ``riffle/page_match.py``, a person or a model, gets the verdict here.

**Pass conditions** (``verdict``): (1) no silent mistake in any case, that is no old page lies on a wrong new page without a
card; (2) no page the reference gets right is anything else than right afterwards; (3) fewer pages are handed to the person.

**A change cannot write its own marks.** ``check`` takes this file, the scoring, and the right answers out of the reference
commit and runs them from there. The changed code runs in a process of its own: it receives page prints and returns pairs, and
never sees an answer. A change that touches the files of ``PROTECTED`` gets no verdict at all: that is for the person to merge.

**What is measured.** Every pair of editions in the measuring set, and every transfer saved on this PC (``riffle/cases.py``), with
the new pages in order, in up to 75 shuffled orders, and 20 times with one page replaced by a page of another document. The right
answer is what the person saved. For the measuring set it is the exact picture and the text of the pages (``by_picture``,
``by_text``), which the pairing never looks at, and where they do not settle it, the pairs the reference is sure of while the pages are in order. For an old page
without an answer, a pair without a card counts as a silent mistake when the reference does not make the same pair.

The measuring set holds page prints (16x16 brightness) and page numbers, no file names, text, or pictures. It stays on this PC, beside the
saved cases, and never goes into the repository.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import pickle
import random
import subprocess
import sys
import tarfile
import tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTECTED = ("tools/reorder_gate.py", "tools/check_reorder.py", "tests/test_reorder_gate.py", "riffle/cases.py")
WORKERS = 4

RIGHT, SILENT = "right", "silently wrong"
# Every threshold by its name in the code. `engine` tries those of the ordinary pairing, `same` those for pages that look the same.
GRIDS = {
    "engine": {
        "page_match._UNCERTAIN_DISTANCE": (.25, .30, .35, .40, .45),
        "page_match._UNCERTAIN_MARGIN": (.02, .03, .04, .05, .06, .08, .10),
        "page_match._GAP_COST": (.30, .35, .40),
    },
    "same": {
        "reorder._SAME_DISTANCE": (.005, .01, .02, .03, .05, .10, .15, .20, .25),
        "reorder._SAME_MARGIN": (.01, .015, .02, .025, .03, .04, .05, .06, .07),
    },
}


# --- the marks ------------------------------------------------------------------------------------------------------

def grade(pair, candidate, right, gone: bool, reference=None) -> str:
    """One old page. ``pair`` is ``[new page, has a card]`` or None; new pages are named by their place in the unshuffled
    edition, foreign ones by None. ``right`` is None when nobody knows the answer, unless ``gone``: then no page is right."""
    if right is None and not gone:
        if pair is None or pair[1]:
            return "no answer"
        return "no answer" if reference == pair else SILENT
    if gone:
        if pair is not None:
            return "wrong (card)" if pair[1] else SILENT
        return RIGHT if candidate is None else "wrong candidate"
    if pair is None:
        return "candidate" if candidate is not None and candidate[0] == right else "missed"
    if pair[0] != right:
        return "wrong (card)" if pair[1] else SILENT
    return "right (card)" if pair[1] else RIGHT


def handed(tally: Counter) -> int:
    return sum(count for name, count in tally.items() if name not in (RIGHT, SILENT, "no answer"))


def verdict(before: dict, after: dict) -> list[str]:
    """Reasons to refuse the change; empty when it passes. Both map ``(document, order, old page)`` to a grade."""
    reasons = []
    if not before or before.keys() != after.keys():
        return ["the two runs did not measure the same pages"]
    silent = [key for key, name in after.items() if name == SILENT]
    if silent:
        reasons.append(f"{len(silent)} silent mistakes, the first at (document, order, old page) {silent[0]}")
    worse = [key for key, name in before.items() if name == RIGHT and after[key] != RIGHT]
    if worse:
        reasons.append(f"{len(worse)} pages that were right no longer are, the first at {worse[0]}: {after[worse[0]]}")
    was, now = handed(Counter(before.values())), handed(Counter(after.values()))
    if now >= was:
        reasons.append(f"not fewer pages for the person: {was} before, {now} after")
    return reasons


# --- the documents ---------------------------------------------------------------------------------------------------

def set_path() -> Path:
    from riffle.cases import cases_dir

    return cases_dir().parent / "reorder-set.json"


def pages_of(block: dict) -> list[tuple]:
    return [(tuple(cells), aspect) for cells, aspect in zip(block["cells"], block["aspect"])]


def documents(set_file: Path | None = None, cases: Path | None = None) -> list[dict]:
    """``{"old": pages, "new": pages, "truth": {old: new}, "gone": old pages without a counterpart, "complete": bool}`` for the
    measuring set and the saved transfers. Where the truth is not complete, the sure pairs of the reference fill it up."""
    from riffle.cases import cases_dir, load_cases

    found = []
    set_file, cases = set_file or set_path(), cases or cases_dir()
    if set_file.is_file():
        for item in json.loads(set_file.read_text(encoding="utf-8"))["pairs"]:
            found.append({"old": pages_of(item["old"]), "new": pages_of(item["new"]), "truth": dict(item["truth"]),
                          "gone": item["gone"], "complete": False})
    for _path, case in load_cases(cases) if cases.is_dir() else []:
        truth = {}
        for row in case["final"]:
            if row["source"] is not None and row["target"] is not None and not row["excluded"]:
                truth[row["source"]] = row["target"]
                truth.update({old: row["target"] for old in row.get("merged", ())})
        found.append({"old": pages_of(case["source"]), "new": pages_of(case["target"]), "truth": truth, "gone": [],
                      "complete": True})
    return found


def orders(count: int, foreign: int):
    """``(old place of each new page or None for a foreign page, foreign page numbers, the replaced page)``"""
    from tools.check_reorder import scenarios

    yield list(range(count)), []
    for _name, order in scenarios(count, random.Random(7), foreign):
        yield order, []
    rng = random.Random(11)
    if count > 12:
        for _ in range(20):
            gone = rng.randrange(5, count - 6)
            order = list(range(count))
            order.pop(gone)
            order.insert(gone + rng.randrange(0, 3), f"F{rng.randrange(foreign)}")
            yield order, [gone]


def questions(found: list[dict]) -> list[dict]:
    result = []
    for number, item in enumerate(found):
        foreign = next((other["new"] for other in found[number + 1:] + found[:number]
                        if not {page[0] for page in other["new"]} & {page[0] for page in item["new"] if page[0]}), None)
        if foreign is None:
            raise SystemExit("The measuring set needs at least two different documents: run `collect` first.")
        plans = list(orders(len(item["new"]), len(foreign)))
        news = [[foreign[int(at[1:])] if isinstance(at, str) else item["new"][at] for at in order] for order, _gone in plans]
        result.append({"old": item["old"], "news": news, "plans": plans})
    return result


# --- the judges ------------------------------------------------------------------------------------------------------

def answer(old: list[tuple], news: list[list[tuple]], settings: list[dict | None]):
    """One after the other for every setting, a list for every order: ``{old page: [new page, has a card]}`` and ``{old page: candidate}``."""
    from riffle import page_match, reorder

    # The same pages meet in every order. Compare each two of them once.
    known: dict = {}
    compare = page_match.distance

    def distance(left, right):
        key = (id(left.cells), left.aspect, id(right.cells), right.aspect)
        if key not in known:
            known[key] = compare(left, right)
        return known[key]

    def prints(pages):
        return [page_match.PageFingerprint(index, cells, aspect) for index, (cells, aspect) in enumerate(pages)]

    def one(source, target, setting, match):
        for name, value in (setting or {}).items():
            name = name.partition(".")[2]
            for module in (page_match, reorder):                # reorder has the engine's values under the same names
                if hasattr(module, name):
                    setattr(module, name, value)
        result = reorder.pair_reordered(match, source, target)
        pairs = {pair.source_index: [pair.target_index, not pair.confident] for pair in result.match.pairs if pair.matched}
        return pairs, dict(result.candidates)

    before = [(module, dict(vars(module))) for module in (page_match, reorder)]
    page_match.distance = reorder.distance = distance
    reorder.closest_pages = lambda *_: {}               # slow, and no part of the verdict: only where a list on the screen starts
    try:
        source, targets = prints(old), [prints(new) for new in news]
        matches = {}
        for setting in settings:
            gap = (setting or {}).get("page_match._GAP_COST", page_match._GAP_COST)
            if gap not in matches:
                matches[gap] = [page_match.match_fingerprints(source, target, gap) for target in targets]
            yield [one(source, target, setting, match) for target, match in zip(targets, matches[gap])]
    finally:
        for module, names in before:                        # the next document starts with the values of the code again
            vars(module).clear()
            vars(module).update(names)


def ask(root: Path, asked: list[dict]) -> list[list[tuple[dict, dict]]]:
    """Runs the code of ``root`` in processes of its own. They get page prints only, not the order or the answers."""
    def child(question: dict):
        with tempfile.TemporaryDirectory(prefix="reorder-gate-") as folder:
            given, back = Path(folder) / "given", Path(folder) / "back"
            given.write_bytes(pickle.dumps((question["old"], question["news"])))
            run = subprocess.run([sys.executable, "-B", "-X", "utf8", __file__, "answer", str(root), str(given), str(back)],
                                 capture_output=True, text=True, encoding="utf-8")
            if run.returncode:
                raise SystemExit(f"The code in {root} failed:\n{run.stderr[-2000:]}")
            return [({int(old): pair for old, pair in pairs.items()}, {int(old): new for old, new in candidates.items()})
                    for pairs, candidates in json.loads(back.read_text(encoding="utf-8"))]

    with ThreadPoolExecutor(WORKERS) as pool:
        return list(pool.map(child, asked))


def named(pair_or_new, order: list):
    """The place in the shuffled edition -> the place in the unshuffled one, or None for a foreign page."""
    if pair_or_new is None:
        return None
    place, *card = pair_or_new if isinstance(pair_or_new, (list, tuple)) else (pair_or_new,)
    return [None if isinstance(order[place], str) else order[place], *card]


def truth_of(item: dict, in_order: tuple[dict, dict]) -> dict[int, int]:
    if item["complete"]:
        return item["truth"]
    taken = set(item["truth"].values())
    sure = {old: new for old, (new, card) in in_order[0].items() if not card and old not in item["gone"] and new not in taken}
    return {**sure, **item["truth"]}


def marks(number: int, item: dict, question: dict, truth: dict, given: list, reference: list) -> dict:
    result = {}
    for at, ((order, gone), (pairs, candidates), (reference_pairs, _)) in enumerate(zip(question["plans"], given, reference)):
        for old in range(len(item["old"])):
            right = truth.get(old)
            result[number, at, old] = grade(named(pairs.get(old), order), named(candidates.get(old), order), right,
                                            old in item["gone"] or (right is not None and right in gone), named(reference_pairs.get(old), order))
    return result


def table(name: str, graded: dict) -> str:
    tally = Counter(graded.values())
    rest = {key: tally[key] for key in sorted(tally) if key not in (RIGHT, SILENT)}
    return f"{name}: right {tally[RIGHT]} · silently wrong {tally[SILENT]} · for the person {handed(tally)} · {rest}"


# --- the commands ----------------------------------------------------------------------------------------------------

def compare(reference_root: Path, candidate_root: Path) -> int:
    found = documents()
    asked = questions(found)
    reference, candidate = ask(reference_root, asked), ask(candidate_root, asked)
    before, after = {}, {}
    for number, item in enumerate(found):
        truth = truth_of(item, reference[number][0])
        for graded, given in ((before, reference), (after, candidate)):
            graded.update(marks(number, item, asked[number], truth, given[number], reference[number]))
    digest = hashlib.sha256(repr(found).encode()).hexdigest()[:12]
    print(f"{len(found)} documents, {sum(len(question['plans']) for question in asked)} orders, set {digest}")
    print(table("reference", before))
    print(table("this change", after))
    reasons = verdict(before, after)
    print("\n".join(["REFUSED", *(f"- {reason}" for reason in reasons)]) if reasons else "PASSED: now the person decides on the merge")
    return 1 if reasons else 0


def check(against: str) -> int:
    def git(*args: str) -> bytes:
        run = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)
        if run.returncode:
            raise SystemExit(run.stderr.decode("utf-8", "replace").strip())
        return run.stdout

    touched = git("diff", "--name-only", against, "--", *PROTECTED).decode().split()
    if touched:
        print(f"REFUSED\n- this change touches the pass conditions or the scoring ({', '.join(touched)}): the person decides on that")
        return 1
    with tempfile.TemporaryDirectory(prefix="reorder-gate-") as folder:
        with tarfile.open(fileobj=BytesIO(git("archive", against, "riffle", "tools"))) as archive:
            archive.extractall(folder, filter="data")
        gate = Path(folder) / "tools" / "reorder_gate.py"
        return subprocess.run([sys.executable, "-B", "-X", "utf8", str(gate), "compare", folder, str(ROOT)]).returncode


def grid_document(task: tuple) -> list[tuple]:
    """Per setting: silent mistakes, right pages lost, pages for the person today, and pages for the person then."""
    number, item, question, settings = task
    given = answer(question["old"], question["news"], [None, *settings])     # None first: the values the code has today
    today = next(given)
    truth = truth_of(item, today[0])
    known: dict = {}                            # many settings give the same answer for an order

    def counts(at: int, one: tuple[dict, dict]) -> tuple[int, int, int, int]:
        key = (at, str(one))
        if key not in known:
            plan = {"plans": [question["plans"][at]]}
            before = marks(number, item, plan, truth, [today[at]], [today[at]])
            after = marks(number, item, plan, truth, [one], [today[at]])
            known[key] = (sum(name == SILENT for name in after.values()),
                          sum(name == RIGHT and after[page] != RIGHT for page, name in before.items()),
                          handed(Counter(before.values())), handed(Counter(after.values())))
        return known[key]

    return [tuple(map(sum, zip(*(counts(at, one) for at, one in enumerate(answers))))) for answers in given]


def grid(which: str) -> int:
    values = GRIDS[which]
    found = documents()
    asked = questions(found)
    settings = [dict(zip(values, tried)) for tried in itertools.product(*values.values())]
    with ProcessPoolExecutor(min(WORKERS, len(found))) as pool:
        by_document = list(pool.map(grid_document, [(n, item, asked[n], settings) for n, item in enumerate(found)]))
    lines = []
    for at, setting in enumerate(settings):
        silent, lost, was, now = map(sum, zip(*(rows[at] for rows in by_document)))
        lines.append((not silent and not lost and now < was, silent, lost, now, setting))
    passed = sorted((line for line in lines if line[0]), key=lambda line: line[3])
    print(f"{len(found)} documents, {len(settings)} settings; with today's values {was} pages for the person")
    print(f"{len(passed)} settings pass (no silent mistake, nothing right lost, fewer pages for the person)")
    print("silent mistakes, right pages lost, pages for the person" + ("; ok = passes" if passed else ""))
    for ok, silent, lost, now, setting in lines if len(lines) < 100 else sorted(lines, key=lambda line: (not line[0], line[1:4]))[:30]:
        print(f"  {'ok' if ok else '  '} {silent:5} {lost:5} {now:5}  " + "  ".join(f"{name}={value}" for name, value in setting.items()))
    return 0


def by_picture(old: list[str], new: list[str]) -> dict[int, int]:
    """Pages that are the same to the last pixel, and only once in each edition. Takes a digest for every page."""
    return {at: new.index(page) for at, page in enumerate(old) if old.count(page) == new.count(page) == 1}


def by_text(old: list[str], new: list[str]) -> tuple[dict[int, int], list[int]]:
    """The answers the text of the pages gives: ``{old page: new page}`` and the old pages that are not in the new edition.
    Only clear cases: the same text on one page of each edition, or much the same text and no other page near it."""
    words = [[Counter(text.split()) for text in pages] for pages in (old, new)]

    def alike(left: Counter, right: Counter) -> float:
        # Share of the old words found again: a new edition adds notes to a page more often than it takes words away.
        return sum((left & right).values()) / max(1, sum(left.values()))

    truth, gone = {}, []
    enough = [sum(page.values()) >= 8 for page in words[0]]
    readable = sum(sum(page.values()) >= 8 for page in words[1]) >= .8 * len(new)
    for at, page in enumerate(words[0]):
        if not enough[at]:
            continue
        same = [place for place, other in enumerate(words[1]) if other == page]
        if len(same) == 1 and words[0].count(page) == 1:
            truth[at] = same[0]
            continue
        near = sorted(((alike(page, other), place) for place, other in enumerate(words[1])), reverse=True)
        if same or not near:
            continue
        rivals = [alike(other, words[1][near[0][1]]) for place, other in enumerate(words[0]) if place != at and enough[place]]
        if near[0][0] >= .85 and max([near[1][0] if len(near) > 1 else 0, *rivals]) <= .6:
            truth[at] = near[0][1]
        elif near[0][0] <= .3 and readable:
            gone.append(at)
    return truth, gone


def collect(pairs: list[str]) -> int:
    from riffle.cases import _prints
    from riffle.page_match import fingerprints
    from riffle.sleek_notes import original_box
    from tools.check_reorder import document_of

    def read(path: str):
        document = document_of(Path(path))
        clips = [original_box(page) or page.rect for page in document]
        return (fingerprints(document), [page.get_text(clip=clip) for page, clip in zip(document, clips)],
                [hashlib.sha256(page.get_pixmap(dpi=100, clip=clip).samples).hexdigest() for page, clip in zip(document, clips)])

    items = []
    for pair in pairs:
        (old, old_text, old_look), (new, new_text, new_look) = (read(part) for part in pair.split("|"))
        truth, gone = by_text(old_text, new_text)
        same = by_picture(old_look, new_look)
        truth, gone = {**truth, **same}, [page for page in gone if page not in same]
        items.append({"old": _prints(old), "new": _prints(new), "truth": sorted(truth.items()), "gone": gone})
        print(f"{len(old)} -> {len(new)} pages; the answer is known for {len(truth)}, and {len(gone)} are gone")
    target = set_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(".partial")
    partial.write_text(json.dumps({"pairs": items}, separators=(",", ":")), encoding="utf-8")
    os.replace(partial, target)
    print(f"{len(items)} pairs in {target}")
    return 0


def main() -> int:
    if sys.argv[1:2] == ["answer"]:                 # the child process of `ask`: the code of another folder
        root, given, back = sys.argv[2:]
        sys.path.insert(0, root)
        old, news = pickle.loads(Path(given).read_bytes())
        Path(back).write_text(json.dumps(next(answer(old, news, [None]))), encoding="utf-8")
        return 0
    sys.path.insert(0, str(ROOT))
    if sys.argv[1:2] == ["compare"]:                # `check` runs the gate of the reference with this
        return compare(Path(sys.argv[2]), Path(sys.argv[3]))
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("collect", help="read the page prints of real editions").add_argument("pairs", nargs="+")
    commands.add_parser("check", help="does this checkout pass?").add_argument("--against", default="origin/main")
    commands.add_parser("grid", help="try every combination of the thresholds").add_argument(
        "which", nargs="?", choices=GRIDS, default="engine")
    args = parser.parse_args()
    if args.command == "collect":
        return collect(args.pairs)
    return grid(args.which) if args.command == "grid" else check(args.against)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
