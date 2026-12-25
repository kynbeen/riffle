"""What the person reads when something fails, or when a result comes with a remark.

The engine speaks to a developer: its messages name the file part that did not fit, and they stay as they are, because the
log needs them and other programs call the engine directly (``tests/test_sleek_engine_contract.py``). The person reads
sentences in their own words (UX principles 1 and 5). The two meet only here: the desktop bridge (``app.py``) and the web
(``web.py``) pass every failure through :func:`say` and every remark through :func:`say_warnings`.

A message the person can act on has a rule in ``_RULES``. Everything else, a broken file part or an unexpected Python error,
becomes one honest sentence about the step that failed. ``tests/test_plain_words.py`` reads every message of the package and
checks what comes out of here, so a new engine message cannot reach the screen in the engine's words.
"""
from __future__ import annotations

import errno
import re
from collections.abc import Iterable

from .engine import PdfComposerError
from .sdocx_end_tag import SdocxEndTagError
from .sdocx_note import SdocxNoteError
from .sdocx_page import SdocxPageError
from .transfer_plan import HandwritingTransferError


_NOTE_FILE_ERRORS = (HandwritingTransferError, SdocxEndTagError, SdocxNoteError, SdocxPageError)


class ScreenError(PdfComposerError, ValueError):
    """A failure whose text is already written for the person."""


_FIT = "두 PDF의 쪽 크기가 다른데, 비교할 글이나 그림을 찾지 못해 필기 자리를 맞출 수 없습니다. "
_NOTE_LOCKED = "이 필기 파일에 암호가 걸려 있어 열 수 없습니다. 필기 앱에서 잠금을 풀고 다시 내보내 주세요."
_RANGE = r"쪽 범위를 읽지 못했습니다: \1. 1-3, 5, 8- 처럼 적어 주세요."

# (engine message, what the person reads). The whole message must match; the first match wins.
_RULES: tuple[tuple[re.Pattern[str], str], ...] = tuple((re.compile(pattern, re.S | re.I), words) for pattern, words in (
    # Opening files
    (r"암호화된 PDF는 지원하지 않습니다: (.+)", r"암호가 걸린 PDF는 열 수 없습니다: \1. 암호를 풀어 저장한 파일을 놓아 주세요."),
    (r"암호화된 대상 PDF는 지원하지 않습니다\.", "새 PDF에 암호가 걸려 있어 열 수 없습니다. 암호를 풀어 저장한 파일을 놓아 주세요."),
    (r"암호화된 .+ 지원하지 않습니다\.", _NOTE_LOCKED),
    (r"PDF(?:를 읽을| 구조를 확인할) 수 없습니다: (.+\.pdf) \(.*", r"PDF를 열지 못했습니다: \1. 파일이 손상됐을 수 있습니다."),
    (r"대상 PDF를 읽을 수 없습니다: .*", "새 PDF를 열지 못했습니다. 파일이 손상됐을 수 있습니다."),
    (r"페이지가 없는 PDF입니다: (.+)", r"쪽이 없는 PDF입니다: \1"),
    (r"페이지가 없는 대상 PDF입니다\.", "새 PDF에 쪽이 없습니다."),
    (r"PDF 파일이 아닙니다: (.+)", r"PDF 파일이 아니거나 찾을 수 없습니다: \1"),
    (r"(Samsung Notes|Notewise|Goodnotes) 파일을 열 수 없습니다: (.+)", r"\1 파일을 열지 못했습니다: \2. 필기 앱에서 다시 내보내 주세요."),
    (r"필기가 들어 있는 \.\w+ 파일을 선택하세요\.", "필기 파일을 찾을 수 없습니다. 옮기거나 지우지 않았는지 확인해 주세요."),
    (r"(?:새 배경으로 사용할|필기를 옮길 대상) PDF.*선택하세요\.", "새 PDF를 찾을 수 없습니다. 옮기거나 지우지 않았는지 확인해 주세요."),
    (r"내장 PDF가 정확히 하나인 Samsung Notes 파일만 지원합니다\.", "PDF 하나를 배경으로 쓴 Samsung Notes 노트만 옮길 수 있습니다."),
    (r"(이 Goodnotes 파일의 쪽 목록을 .+ 파일일 수 있습니다\.) 원본 파일은 그대로입니다\.", r"\1 옛 필기 파일은 그대로입니다."),
    (r"PDF가 아닌 배경을 쓰는 Goodnotes 쪽은 .+", "종이 무늬나 그림을 배경으로 쓴 쪽이 있어 이 Goodnotes 노트는 아직 옮길 수 없습니다."),
    # Matching and placing
    (r"쪽이 너무 많아 자동 매칭을 할 수 없습니다: (\d+쪽) × (\d+쪽)", r"쪽이 너무 많아 짝지을 수 없습니다: 옛 파일 \1, 새 PDF \2"),
    (r"페이지 크기가 다른데 (?:두 문서|공통 쪽).+", _FIT + "내용이 거의 없는 PDF가 아닌지 확인해 주세요."),
    (r"페이지 크기가 다른데 확인한 쪽.+", _FIT + "다른 쪽을 골라 주세요."),
    (r"이 노트 쪽의 템플릿·이미지 배경은 .+", "이 노트 쪽의 배경은 미리 보여 드릴 수 없습니다. 저장하면 옛 쪽 그대로 남습니다."),
    (r"아직 좌표 변환을 검증하지 않은 Goodnotes 필기 종류가 있습니다\.", "이 Goodnotes 노트에는 아직 옮길 수 없는 종류의 필기가 있습니다."),
    (r"해석하지 못한 필기가 있어 여러 쪽을 .+", "읽지 못한 필기가 있어 옛 쪽 여럿을 새 쪽 하나에 모을 수 없습니다."),
    # Saving
    (r"기존 Goodnotes 목차의 .+", "이 Goodnotes 노트에는 목차가 있습니다. 옮기면 목차가 사라지므로 저장하지 않았습니다."),
    (r"원본 .*파일을 덮어쓸 수 없습니다\..*", "옛 필기 파일이나 새 PDF 위에는 저장하지 않습니다. 다른 이름으로 저장해 주세요."),
    (r"결과 SDOCX가 4GB를 넘어 저장할 수 없습니다\.", "결과 파일이 4GB를 넘어 저장할 수 없습니다."),
    (r"새 쪽을 만들 빈 PDF 페이지 템플릿이 .+", "이 노트에는 본떠 만들 빈 쪽이 없어 새로 생긴 쪽을 넣을 수 없습니다."),
    (r"결과에는 한 쪽 이상 포함해야 합니다\.|선택된 페이지가 없습니다\.", "결과에 넣을 쪽이 없습니다. 한 쪽은 남겨 주세요."),
    # Joining documents
    (r"이미 제거되었거나 .+|알 수 없거나 제거된 .+", "이 문서는 이미 목록에 없습니다. 처음으로 돌아가 파일을 다시 놓아 주세요."),
    (r"쉼표 사이에 빈 페이지 범위가 있습니다\.", "쉼표 사이가 비어 있습니다. 1-3, 5, 8- 처럼 적어 주세요."),
    (r"올바르지 않은 (?:범위|쪽 번호)입니다: (.+)", _RANGE),
    (r"(시작 쪽이 끝 쪽보다 큽니다: .+)", r"\1"),
    (r"(\d+)쪽은 문서 범위\(1-(\d+)\) 밖입니다\.", r"\1쪽은 없습니다. 이 문서는 \2쪽까지입니다."),
    # Remarks on a joined PDF
    (r"(.+): 충돌한 양식 필드 (\d+)개의 .+", r"\1: 이름이 겹치는 입력 칸 \2개는 이름을 바꿨습니다."),
    (r"(.+): 선택 페이지 밖과 연결된 부분 양식 (\d+)개가 .+", r"\1: 입력 칸 \2개는 넣지 않은 쪽과 이어져 있어 제대로 움직이지 않을 수 있습니다."),
    (r"(.+): 원본 문서 책갈피는 .+", r"\1: 책갈피는 결과에 들어가지 않습니다."),
    (r"(.+): 문서 첨부 파일은 .+", r"\1: 첨부 파일은 결과에 들어가지 않습니다."),
    (r"(.+): 기존 디지털 서명은 .+", r"\1: 전자 서명은 결과에서 효력이 없습니다."),
))

# The step that failed, for everything without a rule.
_STEPS = {
    "open": "파일을 열지 못했습니다. 파일이 손상되지 않았는지 확인해 주세요.",
    "read": "두 파일의 쪽을 맞추지 못했습니다. 다시 시도해 보고, 또 안 되면 필기 앱에서 다시 내보낸 파일을 놓아 주세요.",
    "preview": "이 쪽의 미리보기를 만들지 못했습니다.",
    "save": "저장하지 못했습니다. 결과 파일은 만들지 않았고, 옛 필기 파일과 새 PDF는 그대로입니다.",
    "join": "저장하지 못했습니다. 결과 파일은 만들지 않았고, 놓으신 PDF는 그대로입니다.",
    "range": "쪽 범위를 읽지 못했습니다. 1-3, 5, 8- 처럼 적어 주세요.",
    "other": "하지 못했습니다. 다시 시도해 주세요.",
}
_NOTE_UNREADABLE = "이 필기 파일을 읽지 못했습니다. 필기 앱에서 다시 내보낸 파일을 놓아 주세요. 옛 필기 파일은 그대로입니다."


def _translate(message: str) -> str | None:
    for pattern, words in _RULES:
        match = pattern.fullmatch(message)
        if match:
            return match.expand(words)
    return None


def _system_failure(exc: BaseException, step: str) -> str | None:
    """A failure of the disk or of another program, also when the engine wrapped it in its own error."""
    seen: set[int] = set()
    cause: BaseException | None = exc
    while cause is not None and id(cause) not in seen:
        seen.add(id(cause))
        if isinstance(cause, OSError):
            if cause.errno == errno.ENOSPC:
                return "저장할 자리가 모자랍니다. 디스크를 비우고 다시 해 주세요."
            if isinstance(cause, PermissionError):
                if step in ("save", "join"):
                    return ("이 자리에 저장할 수 없습니다. 같은 이름의 파일이 다른 프로그램에서 열려 있으면 닫고, "
                            "아니면 다른 폴더를 골라 주세요.")
                return "파일을 열 수 없습니다. 다른 프로그램에서 열려 있으면 닫고 다시 해 주세요."
            if isinstance(cause, FileNotFoundError):
                return "파일을 찾을 수 없습니다. 옮기거나 지우지 않았는지 확인해 주세요."
        cause = cause.__cause__ or cause.__context__
    return None


def say(exc: BaseException, step: str = "other") -> str:
    """The sentence for the person. ``step`` is a key of ``_STEPS``: what was being done when it failed."""
    if isinstance(exc, ScreenError):
        return str(exc)
    # The disk first: the engine's own words for such a failure ("merging failed: ...") hide what the person can do.
    known = _system_failure(exc, step) or _translate(str(exc))
    if known:
        return known
    if step == "read" and isinstance(exc, _NOTE_FILE_ERRORS):
        return _NOTE_UNREADABLE
    return _STEPS[step]


def say_warnings(warnings: Iterable[str]) -> list[str]:
    """Remarks on a finished result. One without a rule is passed on as it is: a remark must not disappear."""
    return [_translate(warning) or warning for warning in warnings]


__all__ = ["ScreenError", "say", "say_warnings"]
