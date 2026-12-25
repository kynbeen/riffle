# Backlog B21 to B25 without a device

**Date:** 2026-12-25
**Device:** Desktop
**Task:** None
**Spec:** None    **Design:** None
**Previous handoff:** docs/handoffs/2026-09-28-01-Riffle-1.0.0-출시와-웹-배포.md
**Coordination:** None

## Current state

The five backlog items that needed no device and no sample file are finished and pushed to `main`. The installed app and the
web still run the released version: a release is the person's decision (B30). Next for an agent is B29, a matching fault found
on the way: Sleek notebooks made from portrait slides are not matched at all.

`main` is at `ad137c6` plus the commit of this handoff. The working tree held nobody else's changes.

## Done this session

- **B21** Every waiting file on the first screen has a `×`. Files that do not fit together are all kept, and the message says what
  is in the way; after one is taken away the job starts by itself.
- **B22** Joining documents: wrong range text stays in its field, the list shows the document numbers of the result line, the move
  buttons are 44×28 px (44×44 on narrow and touch screens), and a removed document can be put back with its pages and order.
- **B23** `riffle/plain_words.py` turns every failure and remark into the person's words, for the desktop and the web. The engine's
  messages are unchanged and go to the log. `tests/test_plain_words.py` reads all messages in the source and checks what comes out.
  Found and fixed with it: the web hid the reason for a refused upload ("the app does not answer"), error texts carried the
  server's temporary path, and a joined PDF could be saved over a PDF it was made from when no page of that PDF was chosen.
- **B24** `riffle/highlight.py`: pages without a pair, or with a doubtful one, are compared once more with a picture in which light
  colours count as paper. It runs after the engine's own matching, also for Sleek notebooks.
- **B25** The warning already covered Notewise and Goodnotes since `25d54a3`; only the proof was missing. Added the tests.

## Decisions and reasons

- Texts are translated at the two entrances (`app.py`, `web.py`), not in the engine: Sleek calls the engine directly.
- An error without a rule becomes one sentence about the step that failed; a remark without a rule is passed on unchanged, because
  a remark must not disappear.
- Removing a document in the joining screen deletes its server copy only at the next removal or addition, or at `←`; that is what
  makes putting it back possible.
- The highlighter step keeps the thresholds of `reorder.py`, and never settles a pair that is doubtful because two pages look alike.

## Considered and not done

| Alternative | Why not |
|---|---|
| Ignore colour in `page_match.fingerprint` itself | It changes what `match_pages` gives Sleek. |
| Fix the portrait notebook fault (B29) now | It changes the engine's results and is outside the five items. |
| Full documents review and refactor review that the repository entry asks for | Not done: only documents touched by these changes were aligned. |

## Changed files

| Repository | Commit | Changed files | What / Why |
|---|---|---|---|
| riffle | `947f90d` | `docs/backlog.md` | IDs for the open items |
| riffle | `ee6a979` | `riffle/plain_words.py`, `app.py`, `web.py`, `page_plan.py`, tests | B23 |
| riffle | `6ec2f87` | `web/src`, `riffle/ui`, `tests/test_screen_flow.py`, `requirements-dev.txt` | B21, B22 |
| riffle | `c80eeb7` | `riffle/highlight.py`, `reorder.py`, `sleek_match.py`, `transfer_plan.py`, `tests/test_highlight.py`, `tools/check_highlight.py` | B24 |
| riffle | `3eb45e7` | `tests/test_panel_ink_formats.py` | B25 |
| riffle | `7a7592c` | `web/src/styles.css`, `riffle/ui` | messages break between words |
| riffle | `ad137c6` | `README.md`, `docs/`, `web/README.md` | documents, items closed, B29 added |

## Verification

| Command and working directory | Result |
|---|---|
| All Python test modules in parallel parts, `C:/dev/riffle` | 289 tests, 0 failed (252 before this session) |
| `npm test`, `web/` | 38 pass, 0 fail |
| CI run 51704338486 on `ad137c6` | passed: 289 Python tests with none skipped, 38 node tests, Docker build |
| `tests/test_screen_flow.py` before the fixes | 7 of 8 failed for the expected reasons; now all pass |
| `tests/test_plain_words.py` before the fixes | failed (overwritten PDF, server path in the text, engine words); now all pass |
| `tests/test_highlight.py` with the step taken out | 3 fail; with it all pass |
| `tests/test_panel_ink_formats.py` with the rule switched off | 2 fail; with it all pass |
| `tools/check_highlight.py`, six lecture PDFs, highlighter painted in memory | silently wrong 0 before and after; right without a card, half the lines painted and pages shuffled: 436 -> 632 of 660 |
| Screenshots of the first and the joining screen, light 1280 px and dark 390 px | looked at; line breaks inside words fixed |

Not run: `tools/check_reorder.py` and `tools/check_review_screen.py` (they need the person's note files), a real desktop window, a
tablet. The highlighter step has not seen a real new edition.

## Open questions / blockers

- `playwright` was installed into the local `venv` and added to `requirements-dev.txt`; other checkouts need
  `pip install -r requirements-dev.txt` for the browser tests, which are skipped without it.
- `THIRD_PARTY_NOTICES.md` still names SortableJS and a licence file that is no longer in the repository. Not changed: unverified
  whether anything in the installer still needs it.
- The browser tests took between 7 and 59 seconds on this PC, probably depending on what else was running.

## Next steps

- [auto] B29: portrait Sleek notebooks. The cause and the check are in the item.
- [you] B20: use the new screen with a real lecture. [you] B30: decide on a release.

## Files to read on resume

- `docs/backlog.md` (B29, B30), `riffle/alignment.py` (`ink_box`), `riffle/highlight.py`, `tests/test_sleek_engine_contract.py`
