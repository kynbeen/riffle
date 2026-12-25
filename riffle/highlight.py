"""Pairs a page with its newly highlighted copy in the new edition (backlog B24).

The brightness print of ``page_match`` sees yellow as grey, so a page with much new highlighter looks like another page. It
then stays without a pair, or its pair is doubtful. This step looks once more at just those pages, with a print in which light
colours count as white paper: a highlighter lets the dark text through and leaves the brightest colour channel of the paper as
it was, so that channel alone shows the page without the highlighter. Dark colours (red or blue text) stay as they are.

The rules are those of ``reorder``: as close as an ordinary pair and clearly closer than every other open page, or it is only
a candidate for the person. A pair the engine is sure of is never touched, nor one that is doubtful because two pages look
alike: with fewer colours to tell them apart this print knows less about that, not more.

``page_match`` stays as it is, because Sleek calls it directly (``tests/test_sleek_engine_contract.py``).
Measured with ``tools/check_highlight.py``; compare its table before and after a change here.
"""
from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import replace

from PIL import Image, ImageChops

from . import pdf as pymupdf
from .alignment import beside_the_column
from .page_match import _GRID, _UNCERTAIN_DISTANCE, _UNCERTAIN_MARGIN, PageFingerprint, PagePair, distance
from .reorder import Reorder, closest_pages, reseat
from .sleek_notes import original_box

_MAX_SIDE = 500
_INK_TOLERANCE = 6
# Brightness of a colour as a share of its strongest channel: yellow 0.89, orange 0.65, pink 0.62, green 0.59; magenta 0.41,
# red 0.30, blue 0.11. The share is the same on white paper and on the grey edge of a letter.
_LIGHT_COLOUR = 0.55


def without_highlighter(image: Image.Image) -> Image.Image:
    red, green, blue = image.convert("RGB").split()
    grey = image.convert("L")
    strongest = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    limit = strongest.point([round(value * _LIGHT_COLOUR) for value in range(256)])
    light = ImageChops.subtract(grey, limit).point([0] + [255] * 255)
    return Image.composite(strongest, grey, light)


def clean_fingerprint(page) -> PageFingerprint:
    """The print of ``page_match.fingerprint``, taken from the page without its highlighter."""
    nothing = PageFingerprint(index=-1, cells=(), aspect=1.0)
    clip = original_box(page)
    rect = clip or page.rect
    if rect.is_empty or rect.is_infinite:
        return nothing
    scale = min(_MAX_SIDE / max(rect.width, rect.height), 4.0)
    options = {} if clip is None else {"clip": beside_the_column(clip, scale)}
    pixmap = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), colorspace=pymupdf.csRGB, alpha=False, **options)
    image = without_highlighter(Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples))
    right, bottom = image.width - 1, image.height - 1
    background = sorted(image.getpixel(at) for at in ((0, 0), (right, 0), (0, bottom), (right, bottom)))[1]
    box = image.point([255 if abs(value - background) > _INK_TOLERANCE else 0 for value in range(256)]).getbbox()
    if box is None or min(box[2] - box[0], box[3] - box[1]) < _GRID:
        return nothing
    values = list(image.resize((_GRID, _GRID), Image.Resampling.BOX, box=box).tobytes())
    average = sum(values) / len(values)
    spread = math.sqrt(sum((value - average) ** 2 for value in values) / len(values)) or 1.0
    cells = tuple((value - average) / spread for value in values)
    return PageFingerprint(index=-1, cells=cells, aspect=(box[2] - box[0]) / (box[3] - box[1]))


def pair_highlighted(
    reorder: Reorder,
    clean_source: Callable[[int], PageFingerprint],
    clean_target: Callable[[int], PageFingerprint],
) -> Reorder:
    """``reorder`` with the pages paired that differ only by highlighter. The callables give the clean print of one page;
    they are asked only for pages that are still open."""
    match = reorder.match
    held = {pair.source_index: pair for pair in match.pairs
            if pair.matched and pair.distance is not None and pair.distance > _UNCERTAIN_DISTANCE}
    olds = [*match.source_only, *held]
    news = [*match.target_only, *(pair.target_index for pair in held.values())]
    if not olds or not news:
        return reorder
    # A page with nothing but light colours leaves an empty print. Two of those say nothing about each other.
    source = {old: item for old in olds if not (item := clean_source(old)).blank}
    target = {new: item for new in news if not (item := clean_target(new)).blank}
    if not source or not target:
        return reorder
    near = {(old, new): distance(source[old], target[new]) for old in source for new in target}

    chosen: dict[int, PagePair] = {}
    candidates = dict(reorder.candidates)
    for old in source:
        if old in reorder.candidates:           # two pages look alike: the person decides
            continue
        new = min(target, key=lambda other: (near[old, other], other))
        best = near[old, new]
        if best > _UNCERTAIN_DISTANCE:
            continue
        rivals = [near[old, other] for other in target if other != new]
        rivals += [near[other, new] for other in source if other != old]
        margin = min(rivals, default=math.inf) - best
        if margin >= _UNCERTAIN_MARGIN:
            chosen[new] = PagePair(old, new, best, None if math.isinf(margin) else margin)
        elif old not in held:
            candidates[old] = new
    if not chosen and candidates == reorder.candidates:
        return reorder

    result = reseat(match, chosen)
    # Highlighter does not move a page. Name only those that also changed their place in the order.
    order = {pair.source_index: pair.target_index for pair in result.matched_pairs if pair.source_index not in reorder.moved}
    moved = {pair.source_index for pair in chosen.values()
             if any((old < pair.source_index) != (new < pair.target_index)
                    for old, new in order.items() if old != pair.source_index)}
    open_pages = set(result.source_only)
    candidates = {old: new for old, new in candidates.items() if old in open_pages and new not in chosen}
    return replace(reorder, match=result, moved=tuple(sorted({*reorder.moved, *moved})), candidates=candidates,
                   closest=closest_pages(result, candidates, *reorder.prints))


__all__ = ["clean_fingerprint", "pair_highlighted", "without_highlighter"]
