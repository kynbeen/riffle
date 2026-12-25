"""새 판에서 쪽 순서가 바뀌어 짝을 못 지은 쪽을 다시 짝짓는다(명세 2026-09-25-01, 사용자 결정 2026-09-25).

쪽 짝짓기(``page_match``)는 순서를 지키며 짝짓는다. 새 판에서 슬라이드 몇 장의 순서가 바뀌면 엇갈린 쪽은
짝을 못 짓고 "새 PDF 에 없는 옛 쪽" 과 "새로 생긴 쪽" 으로 따로 남는다. 실측(병리학 1주차(3) → 필기본):
옛 33쪽과 새 35쪽의 거리 0.018, 옛 24쪽과 새 25쪽 0.153 — 보통 짝(중앙 0.001)과 같은 수준인데 짝이 없었다.

그런 둘이 **보통 짝만큼 닮았고**(``_UNCERTAIN_DISTANCE`` 이하) **다른 후보보다 뚜렷이 가까우면**
(``_UNCERTAIN_MARGIN`` 이상) 짝짓는다 — 엔진이 보통 짝을 "자신 있다" 고 보는 기준과 같다(원칙 0).
새 쪽 순서는 그대로 두고, 옛 쪽이 어느 새 쪽에 얹힐지만 정한다. 닮았지만 애매하면 짝짓지 않고 **후보**로만
돌려준다 — 화면이 두 쪽을 나란히 보여 사람이 정한다.

**다시 볼 쪽.** 짝 없는 옛·새 쪽에 더해, 엔진이 **자신 없이** 지은 짝(카드에 오르던 짝)의 두 쪽도 넣는다. 순서를
지키느라 엔진이 엉뚱한 쪽끼리 자신 없게 짝지어 정답 자리를 막는 일이 있어서다(실측: 옛 28쪽이 거리 0.544 로 새 25쪽을
차지해 옛 24쪽↔새 25쪽 0.153, 옛 28쪽↔새 79쪽 0.015 가 둘 다 짝을 못 지음). 자신 있는 짝은 건드리지 않는다.
밀려난 옛 쪽은 옛 쪽째 남는다(필기가 있으면 카드로 보인다).

**가장 닮은 쪽.** 끝내 짝도 후보도 없는 옛 쪽에는 새 PDF 전체에서 가장 닮은 쪽을 알려 준다. 화면은 `다른 쪽`
띠를 거기서 시작할 뿐 "같은 쪽" 이라고 말하지 않는다 — 후보 기준을 넓히면 빠진 쪽에 엉뚱한 후보를 내밀었다(25%).

**Pages that look the same.** Slides that build up line by line differ by less than the 0.08 the engine asks for, and gave cards
although the right page was there, the same to the pixel. For a pair at most ``_SAME_DISTANCE`` apart, ``_SAME_MARGIN`` is enough.
Lowering the margin for every pair is not possible: it puts a page on one of another document without a card. The values were found
by trying every combination (``tools/reorder_gate.py grid same``, 2026-12-25): 0.01 to 0.25 and 0.01 to 0.05 all pass, and these are
on the careful side of that. Only this step knows the rule: such a pair gets no margin here, which means "nothing else comes near",
and the numbers Sleek reads stay what they were.

측정: ``tools/check_reorder.py`` (새 PDF 쪽 순서를 일부러 섞어 되찾는지 잰다). 이 판정을 바꿀 때는 그 표를 비교한다.
Whether a change may be merged is decided by ``tools/reorder_gate.py check``.

엔진은 바꾸지 않는다. Sleek 이 ``match_pages`` 를 사람 없이 직접 부르므로(``tests/test_sleek_engine_contract.py``)
그 결과는 그대로이고, 이 단계는 필기 옮기기의 분석에서만 덧붙는다.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

from .page_match import (
    _UNCERTAIN_DISTANCE,
    _UNCERTAIN_MARGIN,
    MatchResult,
    PageFingerprint,
    PagePair,
    distance,
)

_SAME_DISTANCE = 0.02
_SAME_MARGIN = 0.04


@dataclass(frozen=True)
class Reorder:
    match: MatchResult
    moved: tuple[int, ...] = ()                                  # 다시 짝지은 옛 쪽(0부터)
    candidates: dict[int, int] = field(default_factory=dict)     # 애매한 옛 쪽 → 가장 닮은 새 쪽
    closest: dict[int, int] = field(default_factory=dict)        # 짝도 후보도 없는 옛 쪽 → 새 PDF 에서 가장 닮은 쪽
    # 판정에 쓴 옛·새 쪽 지문. 저장할 때 다시 돌려 볼 사례로 남긴다(cases.py) — 화면으로는 보내지 않는다.
    prints: tuple = field(default=(), repr=False, compare=False)


def reseat(match: MatchResult, chosen: dict[int, PagePair]) -> MatchResult:
    """Puts each chosen pair on its new page (``chosen`` is keyed by it). The order of the new pages stays."""
    pairs = [[pair.source_index, pair.target_index, pair.distance, pair.margin] for pair in match.pairs]
    if chosen:
        moved = {pair.source_index for pair in chosen.values()}
        for slot in pairs:                                  # 다시 짝지을 옛 쪽은 지금 자리에서 뗀다
            if slot[0] in moved:
                slot[0], slot[2], slot[3] = None, None, None
        for new, pair in chosen.items():                    # 새 쪽 자리에 얹는다 — 새 쪽 순서는 그대로
            at = next(index for index, slot in enumerate(pairs) if slot[1] == new)
            displaced = pairs[at][0]
            pairs[at] = [pair.source_index, new, pair.distance, pair.margin]
            if displaced is not None:                       # 그 새 쪽을 자신 없이 쥐고 있던 옛 쪽은 옛 쪽째 남는다
                pairs.insert(at + 1, [displaced, None, None, None])
        pairs = [slot for slot in pairs if slot[0] is not None or slot[1] is not None]
    return MatchResult(tuple(PagePair(*slot) for slot in pairs))


def closest_pages(
    match: MatchResult, candidates: dict[int, int], source: list[PageFingerprint], target: list[PageFingerprint]
) -> dict[int, int]:
    """For every old page without a pair or a candidate: the new page that looks most like it."""
    closest = {}
    for old in match.source_only:
        if old not in candidates and target:
            closest[old] = min(range(len(target)), key=lambda new: (distance(source[old], target[new]), new))
    return closest


def _same_page(apart: float | None, margin: float | None) -> bool:
    return apart is not None and margin is not None and apart <= _SAME_DISTANCE and margin >= _SAME_MARGIN


def _settled(match: MatchResult) -> MatchResult:
    """Takes the doubt from pairs of pages that look the same."""
    return MatchResult(tuple(replace(pair, margin=None) if pair.matched and not pair.confident and _same_page(pair.distance, pair.margin)
                             else pair for pair in match.pairs))


def pair_reordered(
    match: MatchResult, source: list[PageFingerprint], target: list[PageFingerprint]
) -> Reorder:
    match = _settled(match)
    doubtful = [pair for pair in match.pairs if pair.matched and not pair.confident]
    holds = {pair.source_index: pair.target_index for pair in doubtful}     # 자신 없는 짝의 지금 상대
    olds = [pair.source_index for pair in match.pairs if pair.target_index is None] + list(holds)
    news = [pair.target_index for pair in match.pairs if pair.source_index is None] + list(holds.values())
    chosen: dict[int, PagePair] = {}
    candidates: dict[int, int] = {}
    if olds and news:
        near = {(old, new): distance(source[old], target[new]) for old in olds for new in news}

        def runner_up(old: int, new: int) -> float:
            others = [near[old, other] for other in news if other != new]
            others += [near[other, new] for other in olds if other != old]
            return min(others, default=math.inf)

        for old in olds:
            new = min(news, key=lambda other: (near[old, other], other))
            best = near[old, new]
            if best > _UNCERTAIN_DISTANCE:
                continue
            margin = runner_up(old, new) - best
            if margin < _UNCERTAIN_MARGIN and _same_page(best, margin):
                margin = math.inf                       # the same page: no doubt is left
            if margin >= _UNCERTAIN_MARGIN:
                # 두 옛 쪽이 같은 새 쪽을 고를 수는 없다 — 둘 다 뚜렷이 가까울 수는 없으므로.
                if holds.get(old) != new:
                    chosen[new] = PagePair(old, new, best, None if math.isinf(margin) else margin)
            elif old not in holds:
                candidates[old] = new

    result = _settled(reseat(match, chosen))
    return Reorder(result, tuple(sorted(pair.source_index for pair in chosen.values())), candidates,
                   closest_pages(result, candidates, source, target), (source, target))


__all__ = ["Reorder", "closest_pages", "pair_reordered", "reseat"]
