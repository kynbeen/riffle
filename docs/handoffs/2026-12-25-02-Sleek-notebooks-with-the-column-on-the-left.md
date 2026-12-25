# Sleek notebooks with the column on the left

**Date:** 2026-12-25
**Device:** Desktop
**Task:** None
**Spec:** None    **Design:** None
**Previous handoff:** docs/handoffs/2026-12-25-01-Backlog-B21-to-B25-without-a-device.md
**Coordination:** None

## Current state

Riffle now recognises the notebooks Sleek makes today, and notebooks made from upright (A4 or Letter) slides. The released version
1.0.0 does neither, so moving notes onto a current Sleek notebook works properly only after the next release. That release (B30)
is the person's decision. Nothing else is needed from an agent for this work.

## Done this session

- **B29** (the person asked for it after the first report): upright slides with a note column were paired with nothing, because
  the column showed in the last pixels of the slide. `beside_the_column` in `riffle/alignment.py` cuts at whole pixels.
- **B31**, found while checking B29 on real files: Sleek moved the note column from the right to the left on 2026-10-29
  (sleek-ops `8b602fcc`). Riffle knew only the right side. Both are read now, also an old notebook with the column on the right
  moved onto a new one with the column on the left: ink on the slide stays on the slide, ink on the column keeps its place on it.
- Front pages ("강의를 시작하며") are paired also behind a cover and when they take several pages.

## Decisions and reasons

- The fix changes the pairs `match_pages` returns for notebooks. Its name, arguments, and result shape are unchanged.
- A page without a slide counts as a front page with a left column only in the ivory of Sleek's column: many plain slides have a
  coloured bar on the left.

## Considered and not done

| Alternative | Why not |
|---|---|
| Correct "a note column on the right" in `AGENTS.md` | It is the charter; proposed to the person as B32. |
| Move handwriting on a cover page separately when the column changes sides | Rare; it is shifted like the slides and kept inside the page. |

## Changed files

| Repository | Commit | Changed files | What / Why |
|---|---|---|---|
| riffle | `c88db93` | `riffle/sleek_notes.py`, `alignment.py`, `highlight.py`, `page_ink.py`, `sleek_match.py`, `transfer_plan.py`, `review.py`, `tests/test_sleek_left.py`, test helpers, `tools/fuzz/fuzz.py` | B29, B31 |
| riffle | `760e765` | `README.md`, `docs/current-status.md`, `docs/backlog.md` | documents and items |

## Verification

| Check | Result |
|---|---|
| All Python test modules, in parallel parts | 300 tests, 0 failed |
| `npm test`, `web/` | 38 pass, 0 fail |
| `tests/test_sleek_left.py` before the change | failed for the expected reasons; now passes |
| 27 real notebooks, read only; slides taken out in memory and paired with the notebook again (first 45 slides each) | recognised 27 (2 before); every slide on its page, none doubtful, no placement shaky |
| Content boxes and prints of the two real notebooks with the column on the right | identical to before |
| `tools/fuzz/fuzz.py` 0 to 159 and `fuzz_nw.py` 0 to 79, with random column sides | 240 runs, no problem |

Not run: a real handwritten file on a real left-column notebook, and the result on a tablet (B20).

## Open questions / blockers

- None beyond the items for the person.

## Next steps

- [you] B30: decide on a release. [you] B20: real use. [you] B32: one phrase of the charter.

## Files to read on resume

- `docs/backlog.md`, `riffle/sleek_notes.py`, `tests/test_sleek_left.py`
