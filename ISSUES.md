# Issue backlog

Candidate GitHub issues from a review of the codebase on 2026-12-26. Every bug below was reproduced on
made-up data at that commit, except B12, which was seen in a real import and still needs a shareable
test file. Nothing found was rated Critical.

| ID | Title | Priority |
|---|---|---|
| [B1](#b1-merging-combines-two-roles-at-the-same-company) | Merging combines two roles at the same company | High |
| [B2](#b2-common-job-heading-layouts-are-not-recognised) | Common job heading layouts are not recognised | High |
| [B3](#b3-only-one-education-entry-is-imported) | Only one education entry is imported | High |
| [B4](#b4-product-names-in-bullets-become-header-links) | Product names in bullets become header links | High |
| [B5](#b5-a-second-degree-from-the-same-school-is-lost) | A second degree from the same school is lost | Medium |
| [B6](#b6-a-pdf-with-no-text-imports-successfully) | A PDF with no text imports "successfully" | Medium |
| [B7](#b7-damaged-files-crash-with-a-traceback) | Damaged files crash with a traceback | Medium |
| [B8](#b8-resume-new-exits-0-when-it-fails) | `resume new` exits 0 when it fails | Medium |
| [B9](#b9-truth-guard-misses-numbers-written-as-words) | Truth guard misses numbers written as words | Medium |
| [B10](#b10-basic-spell-check-flags-ordinary-words) | Basic spell check flags ordinary words | Medium |
| [B11](#b11-an-invalid-proofreading-engine-silently-disables-spell-check) | An invalid proofreading engine silently disables spell check | Low |
| [B12](#b12-pdf-import-can-split-a-word-in-two) | PDF import can split a word in two | Low |
| [B13](#b13-international-phone-numbers-are-not-recognised) | International phone numbers are not recognised | Low |
| [F1](#f1-edit-and-remove-warehouse-entries-from-the-cli) | Edit and remove warehouse entries from the CLI | High |
| [F2](#f2-import-word-documents) | Import Word documents | Medium |
| [F3](#f3-print-the-summary-section) | Print the summary section | Medium |
| [F4](#f4-support-a4-paper) | Support A4 paper | Low |
| [E1](#e1-save-the-warehouse-atomically-and-privately) | Save the warehouse atomically and privately | High |
| [E2](#e2-warn-when-a-rewrite-inflates-the-role) | Warn when a rewrite inflates the role | Medium |
| [E3](#e3-consider-recency-and-measurable-results-when-ranking) | Consider recency and measurable results when ranking | Medium |
| [E4](#e4-keep-the-original-awards-heading-and-skill-groups) | Keep the original awards heading and skill groups | Low |
| [T1](#t1-run-the-warehouse-evals-on-a-fixed-sample-profile) | Run the warehouse evals on a fixed sample profile | High |
| [T2](#t2-add-continuous-integration-and-a-linter) | Add continuous integration and a linter | High |
| [T3](#t3-rename-the-app-package) | Rename the `app` package | High |
| [T4](#t4-put-resume_home-handling-in-one-place) | Put `RESUME_HOME` handling in one place | Medium |
| [T5](#t5-remove-dead-code-and-hidden-renderer-state) | Remove dead code and hidden renderer state | Low |
| [D1](#d1-choose-and-add-a-license) | Choose and add a license | High |
| [D2](#d2-add-an-example-pdf-and-a-short-demo) | Add an example PDF and a short demo | Medium |
| [D3](#d3-document-the-release-process-and-keep-a-changelog) | Document the release process and keep a changelog | Low |

## Bugs

### B1. Merging combines two roles at the same company

**Category:** Bug · **Priority:** High

**Problem.** "Software Engineer" (2020 – 2023) and "Senior Software Engineer" (2023 – Present) at the same
company become one job after any `--merge`. `_items_match()` in `app/warehouse.py` treats a title contained
in another as the same, and ignores dates. `_collapse_items()` applies this to jobs already in the warehouse.

**Why it matters.** A promotion disappears, and its bullets are credited to the wrong role and dates.

**Suggested solution.** When both items have dates, require the ranges to match or overlap before merging on
a similar title. Keep merging on an exact title and company.

**Done when**
- Two roles at one company with different dates stay separate after a merge.
- The same job worded slightly differently on two resumes still merges.

### B2. Common job heading layouts are not recognised

**Category:** Bug · **Priority:** High

**Problem.** The importer needs title, company, and dates on one line, joined by `@` or `|`. These collapse
several jobs into one:
- title and dates on one line, company on the next, a layout many LaTeX templates use;
- an em dash in the dates (`Jan 2023 — Present`);
- `Current` instead of `Present`.

See `_DATE_RANGE`, `EXPERIENCE_HEADER_RE`, and `PIPE_EXPERIENCE_RE` in `app/importing/items.py`.

**Why it matters.** Import is the first thing a new user does, and it reports success with wrong data.

**Suggested solution.** Accept `–`, `—`, `-`, and `to`, plus `Current` and `Now`. Treat a non-bullet line ending
in a date range as a heading, and the next non-bullet line as company and location. Warn when a job ends up
with no company.

**Done when**
- Each layout above imports as separate jobs with title, company, and dates.
- Wrapped bullets that mention a year are not split, and existing import tests pass.

### B3. Only one education entry is imported

**Category:** Bug · **Priority:** High

**Problem.** `EducationParser.parse()` in `app/importing/education.py` creates an entry only for the first line.
A second school is appended to the first one's degree: "MSc Computing 2024" then "City College, BSc Math 2020"
gives the degree "MSc Computing City College BSc Math 2020".

**Why it matters.** Anyone with two schools gets a garbled education section on the PDF.

**Suggested solution.** Start a new entry when a non-bullet line follows a completed degree line and looks like a
school (University, College, Institute, School) or uses the `School | Degree` form.

**Done when**
- Two schools import as two entries with their own degree and dates.
- Wrapped degree and coursework lines still join correctly.

### B4. Product names in bullets become header links

**Category:** Bug · **Priority:** High

**Problem.** `ContactInfoParser` scans the whole resume for bare domains, and `_PROFILE_LINK` in `app/render.py`
accepts any bare domain. A bullet mentioning Socket.io or draw.io puts `Socket.io` and `draw.io` next to your
email at the top of the PDF.

**Why it matters.** It is a visible mistake in the most-read line of the resume.

**Suggested solution.** Take bare domains only from the lines above the first section heading. Keep explicit
`https://` links and PDF link annotations.

**Done when**
- Socket.io in a bullet does not appear in the header.
- A personal site in the contact line still does.

### B5. A second degree from the same school is lost

**Category:** Bug · **Priority:** Medium

**Problem.** `_unique_education()` in `app/render.py` keeps one entry per school, and `_find_education()` in
`app/warehouse.py` merges by school alone. With an MSc and a BSc from one university, only the first is printed.

**Why it matters.** A real degree is dropped without a message.

**Suggested solution.** Compare school and degree level or dates, and only collapse entries that agree.

**Done when**
- Two different degrees from one school are kept and printed.
- The same degree worded two ways is still printed once.

### B6. A PDF with no text imports "successfully"

**Category:** Bug · **Priority:** Medium

**Problem.** Importing a PDF without extractable text, such as a scan, exits 0, prints "Done", and saves an empty
warehouse. With `--yes`, it replaces an existing one.

**Why it matters.** It can overwrite good data with nothing.

**Suggested solution.** In `ProfileImporter.import_pdf()`, raise `ValueError` when the text is nearly empty, and
explain that scans aren't supported. `_import_pdf()` already shows `ValueError` cleanly.

**Done when**
- A textless PDF exits 1 with a clear message and `profile.yaml` is unchanged.

### B7. Damaged files crash with a traceback

**Category:** Bug · **Priority:** Medium

**Problem.** A corrupt PDF raises `PdfminerException` from `resume import`. Invalid YAML in `profile.yaml` raises
`ParserError` from `resume`, `resume show`, and other commands.

**Why it matters.** The docs invite hand edits to `profile.yaml`, so a stray bracket is likely, and the error does
not say what to do.

**Suggested solution.** Turn PDF errors into `ValueError` in the importer. Have `ProfileStore.load()` raise its own
error with the file and line number, and have the CLI point to the file and to `resume reset`.

**Done when**
- Both cases print one readable error and exit 1, with no traceback.

### B8. `resume new` exits 0 when it fails

**Category:** Bug · **Priority:** Medium

**Problem.** `_match_job()` in `app/cli.py` prints fetch and input errors, then returns. `resume new /nope.txt` shows
an error and exits 0.

**Why it matters.** Scripts can't tell success from failure.

**Suggested solution.** Return a success flag. `resume new` exits 1 on failure, and the `init` session carries on.

**Done when**
- A missing file and a failed fetch exit 1 from `resume new`.
- The same errors inside `resume init` return to the menu.

### B9. Truth guard misses numbers written as words

**Category:** Bug · **Priority:** Medium

**Problem.** `numbers_in()` in `app/guard.py` only reads digits. Changing "for users" to "for five million users"
passes.

**Why it matters.** Rejecting invented numbers is the project's main promise, and an AI rewrite can break it.

**Suggested solution.** Convert number words, including "dozens", "hundreds", "doubled", and "half", to values before
comparing, so "five" still equals "5".

**Done when**
- An added number word is rejected.
- Changing "5" to "five" is accepted, and "one of" does not trigger a rejection.

### B10. Basic spell check flags ordinary words

**Category:** Bug · **Priority:** Medium

**Problem.** The offline word list flags "app" (suggesting "ape"), "workflows", "dropdowns", and "signup". Building the
PDF then stops to ask whether to continue.

**Why it matters.** It interrupts nearly every build and teaches people to ignore real typos.

**Suggested solution.** Extend `TECH_WORDS` in `app/proofread.py`, and accept a plural when its singular is known.

**Done when**
- Those four words pass, and "depoyment" is still flagged.

### B11. An invalid proofreading engine silently disables spell check

**Category:** Bug · **Priority:** Low

**Problem.** A typo such as `engine = "langtool"` in `config.toml` turns spell checking off without a message, because
`Proofreader` treats any unknown name as off.

**Why it matters.** You think your resume was checked when it wasn't.

**Suggested solution.** Validate the value in `configured_engine()`, warn, and use `auto`.

**Done when**
- An unknown engine prints the valid choices and falls back to `auto`.

### B12. PDF import can split a word in two

**Category:** Bug · **Priority:** Low

**Problem.** One real resume imported "Ollama" as "Ol lama". A likely cause is the tight `x_tolerance=0.5` in
`PdfTextExtractor`, which is there to stop words running together on other resumes.

**Why it matters.** The broken word is printed and no longer matches the job's keyword.

**Suggested solution.** First build a small PDF that reproduces it. Then try a tolerance relative to font size, checked
against the existing import tests.

**Done when**
- A made-up fixture reproduces the split and then passes.
- Tests for missing spaces still pass.

### B13. International phone numbers are not recognised

**Category:** Bug · **Priority:** Low

**Problem.** `_PHONE_RE` in `app/importing/contact_parser.py` only matches the 3-3-4 North American pattern.
`+44 20 7946 0958` imports as no phone number.

**Why it matters.** The PDF has no phone number unless you add it by hand.

**Suggested solution.** Also accept `+` followed by 8 to 15 digits with common separators, in the header lines only.

**Done when**
- UK, Indian, and German examples import, and date ranges are not taken for phone numbers.

## New features

### F1. Edit and remove warehouse entries from the CLI

**Category:** New feature · **Priority:** High

**Proposal.** Entries can be added but not changed or removed. Fixing a title or deleting a bullet means editing
YAML by hand.

**Why it matters.** Import is imperfect, so corrections are part of normal use.

**Suggested implementation.** Add `resume edit <id>` and `resume remove <id>` for `exp.N`, `proj.N`, and bullet ids.
Confirm removals, and do not reuse removed ids.

**Done when**
- Both commands work for jobs, projects, and bullets, and vocabulary is rebuilt afterwards.
- Unknown ids give a clear error.

### F2. Import Word documents

**Category:** New feature · **Priority:** Medium

**Proposal.** Import accepts only `.pdf`. Many people keep their resume as `.docx`.

**Why it matters.** Word files have real paragraphs and lists, so they should import more reliably than PDFs.

**Suggested implementation.** Add a `.docx` text extractor that marks list items with `•`, then reuse
`ProfileImporter.import_text()`.

**Done when**
- The same resume as `.docx` and `.pdf` produces the same jobs, projects, and bullets.

### F3. Print the summary section

**Category:** New feature · **Priority:** Medium

**Proposal.** A summary is imported, stored, and proofread, but `build_data()` in `app/render.py` never prints it.

**Why it matters.** People who have one expect to see it, and nothing says it was left out.

**Suggested implementation.** Add an optional section under the header, off by default, with a review command like
`awards`.

**Done when**
- The summary can be turned on per resume, survives `resume open`, and the page still fits.

### F4. Support A4 paper

**Category:** New feature · **Priority:** Low

**Proposal.** Pages are always US Letter. The template already reads a `paper` value, but nothing sets it.

**Why it matters.** A4 is standard outside North America.

**Suggested implementation.** Add `paper` to `ResumeStyle` and to the `style` prompt.

**Done when**
- Choosing A4 gives a one-page A4 PDF, and the choice is remembered.

## Enhancements

### E1. Save the warehouse atomically and privately

**Category:** Enhancement · **Priority:** High

**Problem.** `ProfileStore.save()` writes straight over `profile.yaml`, so an interruption can leave it cut short.
On a typical setup the file is readable by other users of the machine (mode 644), though it holds a phone number and
work history.

**Why it matters.** It is the only copy of the user's data.

**Suggested solution.** Write to a temporary file in the same folder with mode 600, then `os.replace()` it. Set
`encoding="utf-8"` explicitly.

**Done when**
- A failure during a save leaves the previous file intact.
- New files are created with mode 600 on Linux and macOS.

### E2. Warn when a rewrite inflates the role

**Category:** Enhancement · **Priority:** Medium

**Problem.** "Helped build a service" can become "Led a team that built a service" and pass the truth guard.

**Why it matters.** Overstating your role is the kind of claim an interviewer will ask about.

**Suggested solution.** Rank verbs from supporting to leading. Reject AI rewrites that move up, and warn on user edits.

**Done when**
- The example is rejected for AI rewrites and warned about for user edits.
- Swaps at the same level, such as "Built" to "Developed", pass.

### E3. Consider recency and measurable results when ranking

**Category:** Enhancement · **Priority:** Medium

**Problem.** `BulletScorer` counts matching skills only. A bullet listing five tools beats one with a strong result, and
an old job ranks equally with a current one.

**Why it matters.** Recruiters look for recent work and results.

**Suggested solution.** Add small bonuses for bullets with numbers and for recent jobs, kept below the weight of one
nice-to-have skill.

**Done when**
- Equal skill matches are decided by results, then recency.
- Existing eval picks do not get worse.

### E4. Keep the original awards heading and skill groups

**Category:** Enhancement · **Priority:** Low

**Problem.** `SECTION_ALIASES` puts awards, certifications, leadership, volunteering, and publications together, printed as
"Achievements" and limited to five. Skill groups come from a fixed list in `app/skill_groups.py`, not from the resume's
own labels, so uncommon skills land under "Other".

**Why it matters.** A certification or publication may deserve its own heading.

**Suggested solution.** Store the original heading and skill labels at import, and fall back to today's behaviour when
there are none.

**Done when**
- Certifications print under their own heading.
- A resume's own skill labels are used when present.

## Technical debt

### T1. Run the warehouse evals on a fixed sample profile

**Category:** Technical debt · **Priority:** High

**Problem.** 10 of the 16 evals read `~/.resume/profile.yaml`, with expected answers written for the maintainer's old
warehouse. They are skipped for everyone else, and five fail with the maintainer's current one. The project's own target
is 20 postings; there are five.

**Why it matters.** Matching quality isn't protected against regressions.

**Suggested solution.** Commit a made-up profile under `tests/evals/`, load it in the `warehouse` fixture, and rewrite the
expected answers. Then add postings.

**Done when**
- All evals run and pass on a fresh clone with no `~/.resume`.

### T2. Add continuous integration and a linter

**Category:** Technical debt · **Priority:** High

**Problem.** Nothing runs automatically. The project claims Python 3.11+, but development only uses 3.14 on Linux. A `ruff`
run (rule set F) found unused imports, undefined names in type hints, and a shadowed function that made
`resume check --fix` crash. That crash is now fixed.

**Why it matters.** A linter would have caught that crash before it shipped.

**Suggested solution.** Add `ruff` to the `dev` extra and a GitHub Actions workflow running `ruff check` and `pytest` on
Python 3.11 to 3.14.

**Done when**
- Every push and pull request runs lint and tests, and `ruff check` is clean.

### T3. Rename the `app` package

**Category:** Technical debt · **Priority:** High

**Problem.** The code installs as a top-level package called `app`.

**Why it matters.** It can clash with other projects in a shared environment, and renaming after publishing is harder.

**Suggested solution.** Rename it to `resumeos` before M7, and update imports, `[project.scripts]`, and package data.

**Done when**
- The installed wheel contains only `resumeos`, and `resume` works from a clean install.

### T4. Put `RESUME_HOME` handling in one place

**Category:** Technical debt · **Priority:** Medium

**Problem.** The code that turns `RESUME_HOME` into a folder is repeated in eleven places across nine modules, and
`config.toml` is parsed separately in three.

**Why it matters.** Changing where data lives means finding every copy.

**Suggested solution.** Add `resume_home()` to `app/paths.py` and one config loader.

**Done when**
- `RESUME_HOME` is read in exactly one function, and tests pass unchanged.

### T5. Remove dead code and hidden renderer state

**Category:** Technical debt · **Priority:** Low

**Problem.** `after_render()`, `copy_pdf()`, and `preview_png()` are never called. `ResumeRenderer` passes style, spacing,
and progress between methods through attributes read with `getattr(..., None)`.

**Why it matters.** It makes the renderer harder to follow and change.

**Suggested solution.** Delete the unused functions, and pass a small settings object through the fit loop.

**Done when**
- The unused functions are gone, `_compile()` has no `getattr` fallbacks, and output is unchanged.

## Documentation

### D1. Choose and add a license

**Category:** Documentation · **Priority:** High

**Problem.** There is no `LICENSE` file and no license in `pyproject.toml`.

**Why it matters.** Without one, others have no clear permission to use or contribute. It should be settled before M7.

**Suggested solution.** The owner picks a license; MIT is common for tools like this. The bundled Lato font keeps its own
SIL Open Font License, already in `app/templates/fonts/`.

**Done when**
- `LICENSE` exists, `pyproject.toml` declares it, and the README names it.

### D2. Add an example PDF and a short demo

**Category:** Documentation · **Priority:** Medium

**Problem.** The README has no picture of the output or of the review screen.

**Why it matters.** The PDF is the product, and visitors can't see it.

**Suggested solution.** Render each theme from a made-up profile, and record a short terminal session.

**Done when**
- The README shows at least one PDF and the review screen, with no real personal data.

### D3. Document the release process and keep a changelog

**Category:** Documentation · **Priority:** Low

**Problem.** `docs/milestones/M7.md` covers a first upload, but not versioning, tags, or release notes.

**Why it matters.** Users need to know what changed between versions.

**Suggested solution.** Add `CHANGELOG.md` starting at 0.1.0, and a release checklist in `CONTRIBUTING.md`.

**Done when**
- The changelog covers 0.1.0, and the checklist can be followed from start to finish.
