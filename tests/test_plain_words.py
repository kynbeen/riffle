"""Every message the server can send is in the person's words (riffle/plain_words.py; backlog B23).

The screen's own texts are checked in tests/test_new_ui.py. Here the source of the package is read: each text given to an
exception, to a list of warnings, or straight to a reply goes through the same function the app uses, and what comes out is
checked. A new engine message is covered the moment it is written.
"""
from __future__ import annotations

import ast
import errno
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from riffle.app import _ANALYSIS_MESSAGES, ComposerApi
from riffle.engine import PdfComposerError
from riffle.plain_words import _RULES, _STEPS, ScreenError, say, say_warnings
from riffle.sdocx_transfer import SdocxTransferError
from riffle.transfer_plan import HandwritingTransferError
from tests.test_app import FakeWindow
from tests.test_new_ui import ScreenWordsTests
from tests.test_sdocx_transfer import make_pdf

PACKAGE = Path(__file__).resolve().parents[1] / "riffle"
FILE = "가.pdf"
# Words of the engine, on top of those the screen may not use either.
FORBIDDEN = ScreenWordsTests.FORBIDDEN + [
    "페이지", "정렬", "좌표", "캔버스", "메타데이터", "엔트리", "레이어", "레코드", "해시", "스키마", "바이트", "꼬리표", "블록",
    "참조", "객체", "번째 행", "내장", "병합", "템플릿", "업로드", "서버", "세션",
]
NAMES = {"PDF", "Samsung", "Notes", "Notewise", "Goodnotes", "Riffle", "MB", "GB"}


def faults(sentence: str) -> list[str]:
    text = sentence.replace(FILE, "")
    found = [word for word in FORBIDDEN if word in text.lower()]
    found += [word for word in re.findall(r"[A-Za-z_]+", text) if word not in NAMES]
    if not re.search("[가-힣]", text):
        found.append("no Korean")
    return found


def fill(node: ast.expr) -> list[str]:
    """A string literal as the program would say it, with sample values in the gaps of an f-string."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, ast.BinOp):
        return [left + right for left in fill(node.left) or [""] for right in fill(node.right) or [""]]
    if isinstance(node, ast.IfExp):
        return fill(node.body) + fill(node.orelse)
    if not isinstance(node, ast.JoinedStr):
        return []
    texts = [""]
    for part in node.values:
        if isinstance(part, ast.Constant):
            samples = [part.value]
        else:
            code = ast.unparse(part.value)
            if code == "label":
                samples = ["대상 PDF", "SDOCX 내장 PDF", "원본 배경 PDF"]
            else:
                samples = [FILE if re.search(r"name\b", code) else "broken xref (code=7)" if code == "exc" else "3"]
        texts = [text + sample for text in texts for sample in samples]
    return texts


def messages() -> tuple[list[tuple[str, str, bool]], list[tuple[str, str]]]:
    """(where, text, already written for the person) of every failure, and (where, text) of every remark."""
    failures, remarks = [], []
    for path in sorted(PACKAGE.glob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            where = f"{path.name}:{getattr(node, 'lineno', 0)}"
            if isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call):
                kind = ast.unparse(node.exc.func)
                arguments = [*node.exc.args, *(keyword.value for keyword in node.exc.keywords)]
                # An HTTPException carries its text to the screen as it is.
                plain = kind in ("ScreenError", "HTTPException")
                failures += [(where, text, plain) for item in arguments for text in fill(item)]
            elif isinstance(node, ast.Call) and ast.unparse(node.func) == "_require":        # a helper that raises its text
                failures += [(where, text, False) for text in fill(node.args[1])]
            elif isinstance(node, ast.Call) and ast.unparse(node.func).endswith("append") and "warnings" in ast.unparse(node.func):
                remarks += [(where, text) for item in node.args for text in fill(item)]
            elif isinstance(node, ast.Dict) and path.name in ("app.py", "web.py"):
                for key, value in zip(node.keys, node.values):
                    if isinstance(key, ast.Constant) and key.value == "error":
                        failures += [(where, text, True) for text in fill(value)]
    return failures, remarks


class ServerWordsTests(unittest.TestCase):
    def test_every_failure_reaches_the_person_in_their_words(self):
        failures, _remarks = messages()
        self.assertGreater(len(failures), 200)          # the check really reads the messages
        for where, text, plain in failures:
            if plain:
                self.assertEqual(faults(text), [], (where, text))
                continue
            for error in (HandwritingTransferError(text), PdfComposerError(text), KeyError(text)):
                for step in _STEPS:
                    sentence = say(error, step)
                    self.assertEqual(faults(sentence), [], (where, text, sentence))

    def test_every_remark_on_a_result_is_in_the_persons_words(self):
        _failures, remarks = messages()
        self.assertGreaterEqual(len(remarks), 6)
        for where, text in remarks:
            sentence = say_warnings([text])[0]
            self.assertEqual(faults(sentence), [], (where, sentence))

    def test_progress_words(self):
        for text in _ANALYSIS_MESSAGES.values():
            self.assertEqual(faults(text), [], text)

    def test_every_rule_still_has_a_message_that_needs_it(self):
        failures, remarks = messages()
        texts = [text for _where, text, plain in failures if not plain] + [text for _where, text in remarks]
        for pattern, _words in _RULES:
            with self.subTest(rule=pattern.pattern):
                self.assertTrue(any(pattern.fullmatch(text) for text in texts), "no message of the engine matches this rule")

    def test_no_entrance_sends_the_text_of_an_exception_itself(self):
        for name in ("app.py", "web.py"):
            self.assertNotIn("str(exc)", (PACKAGE / name).read_text(encoding="utf-8"), name)


class SayTests(unittest.TestCase):
    def test_what_the_person_can_act_on_keeps_its_details(self):
        self.assertIn("1주차(1).pdf", say(PdfComposerError("암호화된 PDF는 지원하지 않습니다: 1주차(1).pdf"), "open"))
        broken = say(PdfComposerError("PDF를 읽을 수 없습니다: 1주차(1).pdf (cannot open broken document)"), "open")
        self.assertIn("1주차(1).pdf.", broken)
        self.assertNotIn("cannot", broken)
        fit = say(SdocxTransferError("페이지 크기가 다른데 두 문서의 본문 영역을 찾지 못해 정렬 배율을 정할 수 없습니다. 내용이"), "read")
        self.assertIn("쪽 크기가 다른데", fit)

    def test_a_broken_note_file_says_what_to_do_and_not_what_is_broken(self):
        sentence = say(SdocxTransferError("SDOCX의 ZIP 중앙 디렉터리가 잘렸습니다."), "read")
        self.assertIn("필기 앱에서 다시 내보낸", sentence)

    def test_a_full_disk_or_an_open_file_is_named_even_inside_an_engine_error(self):
        def wrapped(cause: OSError) -> Exception:
            try:
                try:
                    raise cause
                except OSError as inner:
                    raise PdfComposerError(f"PDF 병합에 실패했습니다: {inner}") from inner
            except PdfComposerError as outer:
                return outer

        self.assertIn("자리가 모자랍니다", say(wrapped(OSError(errno.ENOSPC, "No space left")), "join"))
        self.assertIn("다른 프로그램", say(wrapped(PermissionError(errno.EACCES, "denied")), "join"))
        self.assertIn("찾을 수 없습니다", say(FileNotFoundError(errno.ENOENT, "gone"), "read"))

    def test_text_written_for_the_person_is_passed_on(self):
        self.assertEqual(say(ScreenError("고른 쪽이 없습니다."), "save"), "고른 쪽이 없습니다.")

    def test_a_remark_without_a_rule_does_not_disappear(self):
        self.assertEqual(say_warnings(["something new"]), ["something new"])


class EntranceTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.api = ComposerApi()
        self.addCleanup(self.api._close, True)

    def test_the_desktop_window_and_the_web_say_the_same(self):
        from fastapi.testclient import TestClient

        from riffle.web import app

        broken = self.root / "broken.pdf"
        broken.write_bytes(b"not a pdf")
        desktop = self.api.add_paths([str(broken)])["error"]
        with TestClient(app) as client:
            web = client.post("/api/documents", files=[("files", ("broken.pdf", broken.read_bytes(), "application/pdf"))])
            self.assertEqual(web.json()["error"], desktop)
            self.assertEqual(faults(desktop.replace("broken.pdf", FILE)), [], desktop)

            refused = client.post("/api/documents", files=[("files", ("a.txt", b"x", "text/plain"))])
            self.assertEqual((refused.status_code, refused.json()["ok"]), (415, False))
            self.assertEqual(faults(refused.json()["error"]), [])
            with patch("riffle.web.MAX_UPLOAD_BYTES", 4):
                large = client.post("/api/documents", files=[("files", ("a.pdf", b"%PDF-1.7", "application/pdf"))])
            self.assertEqual((large.status_code, large.json()["ok"]), (413, False))
            self.assertIn("MB", large.json()["error"])

            malformed = client.post("/api/ranges", json={"value": "1"})
            self.assertEqual((malformed.status_code, malformed.json()["ok"]), (422, False))
            self.assertEqual(faults(malformed.json()["error"]), [])

    def test_a_joined_pdf_is_never_saved_over_a_pdf_it_was_made_from(self):
        first, second = self.root / "a.pdf", self.root / "b.pdf"
        for path in (first, second):
            make_pdf(path, [path.stem])
        added = self.api.add_paths([str(first), str(second)])["added"]
        order = [{"document_id": added[0]["id"], "page_index": 0}]        # b.pdf is in the list, none of its pages chosen
        before = second.read_bytes()
        reply = self.api.build_result_to_path(order, str(second))
        self.assertEqual(second.read_bytes(), before)
        self.assertFalse(reply["ok"], reply)
        self.assertIn("다른 이름", reply["error"])

        self.api._bind_window(FakeWindow([str(self.root / "b")]))         # the dialog may return the name without .pdf
        import sys
        from types import SimpleNamespace

        webview = SimpleNamespace(FileDialog=SimpleNamespace(OPEN="open", SAVE="save"))
        with patch.dict(sys.modules, {"webview": webview}):
            self.assertFalse(self.api.save_result(order, "b.pdf")["ok"])
        self.assertEqual(second.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
