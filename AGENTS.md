# riffle — project charter

**Charter:** riffle
**Level:** project
**Version:** 0.1.1
**Adopts:** ux-principles, engine-and-entrances, product-names-and-versions

## Purpose

Riffle is one screen for two jobs: moving handwriting from Samsung Notes, Notewise, or Goodnotes 6 onto a new PDF, and merging
PDF documents. It is for a medical student whose lecture PDFs get new editions: the old notes move to the new edition, and the
result is a new file that the original note app opens. A Windows desktop app and a web app share one engine and one screen.

**First principle:** When a cleaner result and keeping the user's handwriting conflict, keep the handwriting; never drop a
stroke silently.

The details behind this summary are in [the UX philosophy](docs/UX-%EC%B2%A0%ED%95%99.md), which decides when principles conflict.

## Users

A medical student, not an engineer, plus classmates and friends; anyone may reach the web app, which has no login. The usual job
is moving old notes onto a new edition of a lecture PDF or a Sleek notebook PDF (a PDF with a note column beside each slide);
merging pages from several PDFs is occasional. They use the desktop app on their own Windows PC, the web app (installable as an
app) on other devices, and export the note files from their tablet themselves.

## Values

1. Preserve the user's work: originals are read-only, results are always new files, and no handwriting is lost without the
   person knowing.
2. The machine does what it can count and measure; the person checks only what the machine is unsure of and knowingly
   approves what cannot be undone.
3. Report status honestly: say what failed or is unchecked, even when a simpler message would look better.
4. Choose good defaults instead of settings and questions; what the file type reveals is not asked.
5. Speak in the user's words and give each thing one name; internal terms stay in the code.

## Experience

The first screen has one drop area. Dropping a note file with a new PDF opens handwriting transfer; several PDFs open merging;
there is no tool to choose. The app matches pages to the end and shows cards only for pages it is unsure of, each with a
one-line reason and the real handwriting overlaid; with nothing to check, it takes two steps: drop, then save. Anyone who wants
can open every page with one click, see which old page went where, and correct any match; the person's choice wins. The preview
and the saved file place handwriting with the same code. Saving with unchecked cards asks once. A saved file that looks wrong in
the note app counts as a failure. Details: the UX philosophy document under `docs/` (it decides when choices conflict),
`README.md`, `docs/current-status.md`, and the redesign spec `2026-09-24-01` under `docs/specs/`.

## Not doing

- An Android app: the redesigned screen is built only for Windows desktop and web (user decision, 2026-09-24).
- A local web version: two entrances (desktop on this PC, web elsewhere) avoid making the user pick one first (2026-09-26).
- Screens made for one other program, such as the Sleek handoff screens: other programs call the engine, command line, or API
  instead (2026-09-24).
- Writing over originals: saving to an original's path is refused.
- Goodnotes table-of-contents input: an unused field is a burden; an original whose table of contents would be lost stops the
  save instead.
- Encrypted PDFs or DRM bypass, and login: public deployments add access control at the host or proxy.

## Signals

- With no unsure page, a transfer ends in two steps: drop, then save.
- The saved file opens in the original note app with every stroke where the preview showed it and no page cut off.
- The pages shown to the person are only those the machine is unsure of; the rest stay one click away.
- When placement is shaky, every match is marked for checking instead of being saved as if it were fine.
