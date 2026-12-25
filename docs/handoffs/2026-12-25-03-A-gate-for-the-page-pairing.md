# A gate for the page pairing

**Date:** 2026-12-25
**Device:** Laptop
**Task:** None
**Spec:** None    **Design:** None
**Previous handoff:** docs/handoffs/2026-12-25-02-Sleek-notebooks-with-the-column-on-the-left.md
**Coordination:** None

## Current state

B1, B3, B16, B17, B18, B19, B27 are closed; B4, B5, B6, B8 are merged into B20 and B2 or no longer apply. The open items that wait for
the person say what to do. No behaviour of the app changed on `main`. One change of the pairing waits for a yes or no: **B33**, on the
branch `same-page-pairs`.

## Done this session

- `tools/reorder_gate.py`: `collect` (page prints of real editions), `check` (pass or refuse, scored by the code of `origin/main`),
  `grid engine|same` (threshold values). The answers are the pictures and the text of the pages, not the pairing itself.
- `tests/test_sdocx_rebuild.py`: a note page with a template or a picture as background is saved byte for byte.
- README: Goodnotes was checked on three real files, and the screen does not show separate note pages.

## Verification

| Check | Result |
|---|---|
| `tests/test_reorder_gate.py` (15), reorder, cases, page, rebuild, preserved pages (35) | 0 failed |
| 53 real Samsung note files | one separate page each, blank, plain colour; previews right |
| Two real Goodnotes exports, 48 and 125 pages | all 1,053 and 2,145 strokes follow their page |
| `grid engine`, 105 settings | today's 0.35 / 0.08 stay. Margin 0.06 for all pairs: one silent mistake |
| `grid same`, 81 settings | 32 pass; distance 0.01 to 0.25 and margin 0.01 to 0.05 make no mistake |
| `check` of the change on `same-page-pairs` | PASSED: questions 2,120 -> 1,160, silent 0, nothing right lost |
| Five real transfers with that change | same pairs, 10 cards instead of 20 |

Not run: the whole test suite, the browser tests, and the documents and refactor reviews the repository entry asks for.

## Next steps

- [you] B33: yes or no. After a yes: rebase `same-page-pairs` on `main`, run `python tools/reorder_gate.py check`, merge.
- [you] B20: one try with a real lecture.

## Files to read on resume

- `docs/backlog.md` (B33, B20), `tools/reorder_gate.py`
