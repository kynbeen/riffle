"""Sleek 필기본 쪽에서 원래 강의록 쪽이 놓인 상자를 찾는다.

Sleek 필기본(``<강의> 필기.pdf``)은 강의록 쪽을 쪽 맨 위에 배율 1로 끼워 넣고(Form XObject), 옆에 쪽 높이 전체를
덮는 필기 칸을 칠한다. 필기가 길면 쪽이 아래로만 늘어나고 원래 쪽 자리는 그대로다.

The column stood on the right from the first edition (2026-09-16) and stands on the **left** since 2026-10-29 (sleek-ops
``pipeline/notes_study/pages.py``); the slide then begins where the column ends. Both are read, because people hold
handwriting in old notebooks. A newer notebook may also open with a cover, which has no column.

쪽 짝짓기·정렬이 필기 칸의 글까지 본문으로 보면 족첵 쪽과 전혀 달라 보인다(실측: 67쪽 중 25쪽만
짝지음). 그래서 두 흔적 — 맨 위 한쪽 끝에 붙은 끼운 쪽, 나머지 폭을 쪽 높이 전체로
채운 사각형 — 이 모두 있을 때만 필기본 쪽으로 보고 원래 쪽 상자로 좁힌다. 둘 중 하나라도 없으면
일반 쪽이다.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_TOLERANCE = 1.0
_MIN_ORIGINAL_SHARE = 0.3
_COLUMN_FILL = re.compile(rb"0?\.992\d*\s+0?\.98\d*\s+0?\.945\d*\s+rg\b")       # the ivory of the column (PANEL_FILL of Sleek)
_RECT = re.compile(rb"(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+re\b")


def _placed_forms(page) -> list[tuple[float, float, float]]:
    """(left, right, bottom) of the embedded pages that stand at the top, against the left or the right edge of the page."""
    rect = page.rect
    found = []
    for _xref, _name, invoker, bbox in page.get_xobjects():
        if invoker != 0:
            continue
        x0, y0, x1, y1 = bbox
        top, bottom = rect.height - y1, rect.height - y0
        at_left = abs(x0) <= _TOLERANCE and x1 < rect.width - _TOLERANCE
        at_right = x0 > _TOLERANCE and abs(x1 - rect.width) <= _TOLERANCE
        if ((at_left or at_right) and abs(top) <= _TOLERANCE and bottom > _TOLERANCE
                and x1 - x0 > rect.width * _MIN_ORIGINAL_SHARE):
            found.append((0.0 if at_left else x0, x1, bottom))
    return found


def _columns(page) -> list[tuple[float, float]]:
    """(left, right) of the filled rectangles of full page height that touch the left or the right edge of the page."""
    rect = page.rect
    found = []
    for match in _RECT.finditer(page.read_contents()):
        x, y, width, height = map(float, match.groups())
        if abs(y) > _TOLERANCE or abs(height - rect.height) > _TOLERANCE or width <= 0:
            continue
        if abs(x + width - rect.width) <= _TOLERANCE:
            found.append((x, rect.width))
        elif abs(x) <= _TOLERANCE:
            found.append((0.0, width))
    return found


def _split(page):
    """(slide box, column) of a notebook page with a slide, or ``None``."""
    if page.rotation:
        return None
    forms = _placed_forms(page)
    if not forms:
        return None
    columns = _columns(page)
    for left, right, bottom in forms:
        for column in columns:
            if abs(column[0] - right) <= _TOLERANCE if left == 0.0 else abs(column[1] - left) <= _TOLERANCE:
                from . import pdf as pymupdf

                return pymupdf.Rect(left, 0, right, bottom), column
    return None


def original_box(page):
    """Sleek 필기본 쪽이면 원래 쪽 상자(``Rect``), 아니면 ``None``."""
    try:
        found = _split(page)
    except Exception:
        return None
    return None if found is None else found[0]


def content_rect(page):
    """본문 비교에 쓸 영역: 필기본 쪽이면 원래 쪽 상자, 아니면 쪽 전체."""
    return original_box(page) or page.rect


# ---------------------------------------------------------------- 필기본 파일 전체(명세 2026-09-25-03)

@dataclass(frozen=True)
class NotesPage:
    """필기본 쪽 하나의 배치. ``lecture`` 는 끼운 강의록 쪽 상자 — 맨 앞 전용 쪽이면 ``None``.

    ``panel_left`` 부터 ``panel_right`` 까지가 필기 칸이다. 강의록 영역 밖(칸과, 쪽이 늘어나 생긴 강의록 아래)이
    손필기를 옮길 **여백**의 후보다.
    """

    lecture: object | None
    panel_left: float
    panel_right: float
    key: str | None = None

    @property
    def column_on_the_left(self) -> bool:
        return self.panel_left <= 0.0

    def in_column(self, x: float, slack: float = 0.0) -> bool:
        return x <= self.panel_right + slack if self.column_on_the_left else x >= self.panel_left - slack

    def in_slide(self, x: float, y: float, slack: float) -> bool:
        box = self.lecture
        return (box is not None and x <= box.x1 + slack and y <= box.y1 + slack
                and (box.x0 <= 0.0 or x >= box.x0 - slack))


def page_layout(page, *, with_key: bool = False) -> NotesPage | None:
    """필기본 쪽이면 배치, 아니면 ``None``. 맨 앞 전용 쪽(「강의를 시작하며」)은 칸만 있고 강의록 쪽이 없다.

    ``with_key`` 면 끼운 강의록 쪽의 내용 열쇠(:func:`lecture_key`)도 붙인다.
    """
    try:
        found = _split(page)
        if found is not None:
            box, (left, right) = found
            left, right = (0.0, box.x0) if box.x0 > 0.0 else (box.x1, right)
            return NotesPage(box, left, right, lecture_key(page) if with_key else None)
        if page.rotation or _placed_forms(page):
            return None
        width = page.rect.width
        columns = _columns(page)
        lefts = [left for left, _right in columns if width * _MIN_ORIGINAL_SHARE < left]
        if lefts:
            return NotesPage(None, min(lefts), width)
        # Many slides have a coloured bar on the left. Without a slide beside it, only the colour of the column tells.
        rights = [right for left, right in columns if left == 0.0 and right < width * (1 - _MIN_ORIGINAL_SHARE)]
        if rights and _COLUMN_FILL.search(page.read_contents()):
            return NotesPage(None, 0.0, max(rights))
    except Exception:
        return None
    return None


def is_notes_document(document) -> bool:
    """쪽의 절반 이상이 필기본 쪽이면 필기본 파일이다. 스위치를 두지 않는다(원칙 4)."""
    count = document.page_count
    if count < 1:
        return False
    found = sum(page_layout(document[index]) is not None for index in range(count))
    return found * 2 >= count


_REFERENCE = re.compile(r"(\d+) 0 R")
_KEY_OBJECT_LIMIT = 4000


def lecture_key(page) -> str | None:
    """끼운 강의록 쪽의 **내용** 열쇠 — 끼운 틀이 가리키는 객체를 모두 따라가 바이트째 해시한다.

    Sleek 은 필기가 길면 같은 강의록 쪽을 이어서 다시 싣는다. 그 사본들은 그림으로 비교하면 렌더 흔들림 때문에
    다르게 나오지만(실측 병리학 1주차(1): 그림 해시로 0묶음), 내용 바이트는 같다(12묶음 모두 잡힘). 객체 번호는
    파일마다 달라 지우고 모양과 스트림만 본다.
    """
    import hashlib

    document = page.parent
    forms = [xref for xref, _name, invoker, bbox in page.get_xobjects()
             if invoker == 0 and (abs(bbox[0]) <= _TOLERANCE or abs(bbox[2] - page.rect.width) <= _TOLERANCE)]
    if not forms:
        return None
    digest = hashlib.sha1()
    seen: set[int] = set()
    stack = [forms[0]]
    while stack and len(seen) < _KEY_OBJECT_LIMIT:
        xref = stack.pop()
        if xref in seen or xref <= 0:
            continue
        seen.add(xref)
        try:
            body = document.xref_object(xref, compressed=True)
            digest.update(_REFERENCE.sub("R", body).encode("latin-1", "replace"))
            if document.xref_is_stream(xref):
                digest.update(document.xref_stream_raw(xref) or b"")
        except Exception:
            return None
        stack.extend(reversed([int(number) for number in _REFERENCE.findall(body)]))
    return digest.hexdigest()


def panel_text_boxes(page, layout: NotesPage) -> list[tuple[float, float, float, float]]:
    """강의록 영역 밖에 있는 Sleek 글 줄 상자(쪽 좌표). 여백을 찾을 때 비켜야 할 곳이다."""
    boxes = []
    for x0, y0, x1, y1, *_rest in page.get_text("words"):
        if layout.in_slide(x1, y1, _TOLERANCE) and (layout.lecture.x0 <= 0.0 or x0 >= layout.lecture.x0 - _TOLERANCE):
            continue
        boxes.append((x0, y0, x1, y1))
    return boxes


def panel_extent(page, layout: NotesPage) -> float:
    """필기 칸의 글이 실제로 끝나는 높이(쪽 좌표). 반복 묶음 안에서 필기 흐름의 **상대 위치**를 잴 때 쓴다."""
    bottoms = [y1 for x0, _y0, _x1, y1 in panel_text_boxes(page, layout)
               if layout.panel_left <= x0 < layout.panel_right]
    return max(bottoms, default=0.0)


__all__ = [
    "NotesPage", "content_rect", "is_notes_document", "lecture_key", "original_box",
    "page_layout", "panel_extent", "panel_text_boxes",
]
