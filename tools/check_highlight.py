r"""Measures the pairing of pages with new highlighter on real lecture PDFs (``riffle/highlight.py``, backlog B24).

    python tools/check_highlight.py <lecture PDF> <lecture PDF> [...]

The files are only read: highlighter is painted in memory. Each PDF is the old edition, and its painted copy the new one. The
pages of the next PDF in the list serve as foreign pages. Every page of the new edition is painted in one of three strengths,
in ten colours, and the edition is then left in order, shuffled, or given foreign pages in place of some of its own.

Per old page: right · silently wrong (on another page, and no card; **one of these makes the run fail**) · wrong (card) ·
right (card) · candidate · missed. "Before" is the pairing without the highlighter step. For an old page the new edition no
longer has, right means that it stays without a pair.

2026-12-25, six lecture PDFs (pharmacology, preventive medicine; up to 40 pages each): silently wrong 0 before and after.
Right without a card, half the lines painted: in order 109 -> 158 of 165, shuffled 436 -> 632 of 660, with foreign pages
457 -> 635 of 660.
"""
from __future__ import annotations

import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from riffle import pdf as pymupdf  # noqa: E402
from riffle.highlight import clean_fingerprint, pair_highlighted  # noqa: E402
from riffle.page_match import fingerprint, match_fingerprints  # noqa: E402
from riffle.reorder import pair_reordered  # noqa: E402

COLOURS = [(1, 1, 0), (1, .92, .23), (.56, .93, .56), (0, 1, 0), (0, 1, 1), (.6, .8, 1), (1, .5, .75), (1, .41, .71),
           (1, .6, 0), (.8, .6, 1)]
STRENGTHS = {"a few lines": .15, "half the lines": .5, "every line": 1.0}
PAGE_LIMIT = 40


def paint(page, share: float, rng: random.Random) -> None:
    lines = [pymupdf.Rect(line["bbox"]) for block in page.get_text("dict")["blocks"] for line in block.get("lines", [])]
    if not lines:                                   # a scanned page: bands where text usually stands
        width, height = page.rect.width, page.rect.height
        lines = [pymupdf.Rect(width * .1, height * y / 12, width * .9, height * (y + .7) / 12) for y in range(2, 11)]
    for rect in rng.sample(lines, max(1, round(len(lines) * share))):
        if rect.width > 1 and rect.height > 1:
            mark = page.add_highlight_annot(rect)
            mark.set_colors(stroke=rng.choice(COLOURS))
            mark.update()


def prints(path: Path, share: float = 0.0) -> list[tuple]:
    rng = random.Random(3)
    result = []
    with pymupdf.open(path) as document:
        for index in range(min(document.page_count, PAGE_LIMIT)):
            page = document[index]
            if share:
                paint(page, share, rng)
            result.append((fingerprint(page), clean_fingerprint(page)))
    return result


def editions(count: int, foreign: int):
    """Orders of the new edition; a negative number is a foreign page."""
    rng = random.Random(5)
    yield "in order", list(range(count))
    for _ in range(4):
        order = list(range(count))
        for _ in range(4):
            order.insert(rng.randrange(count), order.pop(rng.randrange(count)))
        yield "shuffled", order
    for _ in range(4):
        order = list(range(count))
        for at in rng.sample(range(count), max(1, count // 8)):
            order[at] = -1 - rng.randrange(foreign)
        yield "foreign pages", order


def judge(result, order: list[int]) -> Counter:
    tally: Counter = Counter()
    where = {old: new for new, old in enumerate(order) if old >= 0}
    for pair in result.match.pairs:
        old = pair.source_index
        if old is None:
            continue
        right = pair.target_index == where.get(old)
        if pair.target_index is None and not right:
            tally["candidate" if result.candidates.get(old) == where[old] else "missed"] += 1
        else:
            tally[("right" if right else "silently wrong") if pair.confident else ("right (card)" if right else "wrong (card)")] += 1
    return tally


def measure(task: tuple[Path, Path, str]) -> dict:
    path, other, strength = task
    old, painted, foreign = prints(path), prints(path, STRENGTHS[strength]), prints(other, STRENGTHS[strength])
    rows: dict = {}
    for name, order in editions(len(old), len(foreign)):
        new = [painted[item] if item >= 0 else foreign[-1 - item] for item in order]
        source, target = [item[0] for item in old], [item[0] for item in new]
        before = pair_reordered(match_fingerprints(source, target), source, target)
        after = pair_highlighted(before, lambda index: old[index][1], lambda index: new[index][1])
        for label, result in (("before", before), ("after", after)):
            rows.setdefault((strength, name, label), Counter()).update(judge(result, order))
    return rows


def main() -> int:
    paths = [Path(item) for item in sys.argv[1:]]
    if len(paths) < 2:
        raise SystemExit(__doc__)
    tasks = [(path, paths[(at + 1) % len(paths)], strength) for at, path in enumerate(paths) for strength in STRENGTHS]
    total: dict = {}
    with ProcessPoolExecutor(6) as pool:
        for rows in pool.map(measure, tasks):
            for key, tally in rows.items():
                total.setdefault(key, Counter()).update(tally)
    columns = ["right", "right (card)", "candidate", "missed", "wrong (card)", "silently wrong"]
    print(f"{'':42}" + "".join(f"{name:>15}" for name in columns))
    for (strength, name, label), tally in sorted(total.items(), key=lambda row: (list(STRENGTHS).index(row[0][0]), row[0][1], row[0][2] == "after")):
        print(f"{strength:16}{name:18}{label:8}" + "".join(f"{tally[column]:15}" for column in columns))
    return 1 if any(tally["silently wrong"] for (_s, _n, label), tally in total.items() if label == "after") else 0


if __name__ == "__main__":
    sys.exit(main())
