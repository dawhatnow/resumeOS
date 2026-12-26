# Architecture

resumeOS turns a job posting into a truthful, tailored, one-page resume PDF,
locally and for $0. Two halves:

- **Warehouse (M1):** every resume you've written, merged into
  `~/.resume/profile.yaml`. Inventory, never invented.
- **Compile (M2, M3, M6):** job posting → match → review → (optional AI
  rewrite) → truth guard → Typst PDF.

```
resume new <url|file|->
  JobSourceRouter ─► JobAnalyzer ─► ResumePlanner ─► print_plan
  (fetch/paste)      (clean, terms)  (score, pick)      │
                                                        ▼
  PDF ◄─ ResumeRenderer ◄─ PlanReviewer ◄─── "build the PDF?"
  (Typst, fit loop)        (toggle/edit/rewrite/check)
                               │   every edit / rewrite
                               └─► TruthGuard (+ Proofreader before build)
```

## Principles

1. **The one-pager is an output. The profile is inventory.** Import is the
   on-ramp, not the ceiling. `--merge` unions another PDF; it does not
   replace.
2. **User-authored text is truth.** Import and `resume add` write what the
   user already wrote. Nothing invents jobs or bullets.
3. **Small classes.** Import is a facade over parsers. Merge/add live in
   `app/warehouse.py`. The CLI does not contain merge logic.

## Warehouse flow (M1)

```
PDF ──► ProfileImporter ──► Profile
                                │
                    ProfileMerger (optional)
                                │
                         ProfileStore
                          ~/.resume/profile.yaml
```

`resume import` writes a new warehouse. `resume import --merge` loads the
existing one, unions the incoming PDF, prints a report, then saves.
`resume add` appends a job, project, or bullet. `resume show` prints IDs
and counts.

## Merge rules (`app/warehouse.py`)

- Same job/project = same title + org, or a close match on both (word
  overlap, or one title contained in the other). Position on the resume
  doesn't matter. Keep existing IDs. Union bullets; skip duplicate text.
  Mint `exp.1.N` only for new lines. Dates aren't compared, so two roles at
  one company can merge (ISSUES.md B1).
- New job/project = append with the next `exp.N` / `proj.N`.
- Skills, links, education details = union. Personal blanks fill from the
  incoming PDF. Existing summary wins.
- Vocabulary is rebuilt after every merge/add.

## Import (`app/importing/`)

`ProfileImporter` is a facade over:

1. **`PdfTextExtractor`** — `pdfplumber` with `x_tolerance=0.5`. Default
   tolerance (and pypdf) drop spaces around styled/hyperlinked spans.
2. **`LinkAnnotationExtractor`** — PDF `/Annots` URIs, because "LinkedIn"
   often has no visible URL.
3. **`ContactInfoParser`** — email/phone/URLs; first non-blank line as name.
4. **`SectionSplitter`** — heading aliases. Text before the first heading
   is `"header"`.
5. **`ExperienceItemParser` / `ProjectItemParser`** — see below.
6. **`SkillsParser`** — category lines + `AWS(S3, ECS, ECR)` expansion.
7. **`EducationParser`** — school, degree+date, detail bullets.
8. **`VocabularyBuilder` / `BulletTechTagger`** — declared tech union;
   tag bullets with terms they actually mention (longest first).

### Continuation-aware item parsing

A wrapped bullet looks like a new header if you treat every non-bullet
line as a new item. That turned 4 jobs into 19. A non-bullet line starts
a new item only on a **positive header signal**; otherwise it folds onto
the previous bullet or `location`.

- Experience header: `Title @ Org May 2026 – Aug 2026`, or
  `Title | Org May 2026 – Aug 2026` (a single `Dec 2026` also works).
- Project header: `My Project § Code Python, PyTorch, AWS`, or
  `My Project | Python, PyTorch, AWS GitHub`. Trailing labels (GitHub, Team
  project, Merged, PR #19) are stripped, and a wrapped bullet that contains a
  pipe is not a header: only short comma-separated names count.
- "Open Source Contributions" is read as more projects.

Resumes with other layouts still collapse into one item (ISSUES.md B2).

### Skills: match category labels at line start

Joining the whole skills section and splitting on `Category:` ate the last
skill when it touched the next label (`Golang\nFrameworks` → dropped
Golang). Category labels are only recognized at the start of a physical
line.

## Persistence

`ProfileStore` writes dataclasses through PyYAML and rebuilds nested
objects on load. Path is `~/.resume/profile.yaml`. `ProfileStore.reset()` renames it to a
timestamped backup rather than deleting it, so `resume reset` can be undone.
It doesn't need to parse the file, so a damaged one can be reset too.

`ResumePathResolver` accepts `~`, quotes, `file://`, and Windows paths
under WSL.

## M5 — fetch (`app/fetching/`)

Greenhouse / Lever / Ashby public APIs (no keys), then JSON-LD `JobPosting`
or page text for any other site; JS-only pages ask you to paste. See M5.md.

## M2 — match (`app/analyzing/`, `app/planning/`)

- `TermIndex` (`terms.py`): built-in tech lexicon + your vocabulary + your
  `~/.resume/vocab/aliases.yaml`, all resolved to canonical keys. Longest
  match first with span masking (C++ never also counts as C). Case rules
  for Go/C/R/REST. `IMPLIES`: PostgreSQL counts as SQL, PyTorch as ML.
- `KeywordMatcher`: JD sections (Requirements / Nice to have / Benefits…)
  → must / nice / keywords, plus either/or groups ("Tableau, Power BI, or
  similar"). Degree lines are skipped.
- `BulletScorer` / `ResumePlanner`: 3 / 2 / 1 per unique term per item
  (must / nice / other); top 3 jobs, 3 projects, up to 4 bullets.
- `choose_bullets` (`planning/selector.py`): picks bullets one at a time. A
  skill already shown counts a quarter, so variety wins over repetition. A
  bullet is skipped when the others already contain 70% of its words and all
  its numbers, because merged resumes often word the same work twice.
- `SemanticMatcher` (`semantic.py`, optional `[embeddings]` extra): local
  bge-small via fastembed/ONNX. Bullets close in meaning to a JD
  requirement line get up to +2 (a keyword must-have is +3). Ranks only —
  coverage stays keyword-based because that's what an ATS sees.
- Evals on real postings: `tests/evals/` (see M2.md).

## M3 — review + PDF (`app/review.py`, `app/guard.py`, `app/render.py`)

- **Review** works on a copy of the plan; edits live in `plan.edits` and are
  never written to the warehouse.
- **TruthGuard** — `check_bullet` (your edits): no new numbers, no tech the
  bullet's own job/project doesn't back, length cap. `check_rewrite` (AI):
  the same, plus no dropped numbers or job keywords.
- **Renderer** — data goes to `templates/resume.typ` as JSON (never parsed
  as markup), bundled and Typst-embedded fonts only. Every gap in the template is a
  multiple of one number, so the fit loop can stretch or squeeze the page:
  largest font that fits → tighten gaps → drop the lowest-scoring bullet →
  refill what fits → widen gaps to fill the page. Output to the Windows
  Desktop under WSL.
- **Display-only grouping:** skills are grouped by `app/skill_groups.py`;
  `tidy_education()` splits one-line `School | Degree Date` entries, including
  ones already saved; achievements come from `other_sections["awards"]`,
  capped at five. None of this changes the warehouse.
- **Proofreading is optional.** If it can't start, review says so and carries on.

## M6 — AI rewrite (`app/ai/`)

`load_provider()` reads `~/.resume/config.toml`; one `OpenAICompatibleProvider`
covers Ollama (default), Groq, Gemini, OpenRouter. Keys only from env vars.
`BulletWriter`: cache → one batched call → guard → one retry with reasons →
original. Accepted answers are cached in `~/.resume/cache/rewrites/` and
re-verified on reuse.

## Proofreading (`app/proofread.py`)

Style rules in plain code (weak openers, first person, placeholders, tense,
repeated verbs) + spelling/grammar from LanguageTool (optional
`[grammar]` extra, local, en-CA) or an offline word list. Tech names,
acronyms, your vocabulary and `~/.resume/dictionary.txt` are never typos.

## M4 — application history (`app/applications.py`)

Each export also writes `~/.resume/applications/<date_company_role>/`
(job, reviewed plan, printed data, diff vs warehouse, PDF, meta).
`resume ls / open / export / status`. Reopen re-reads the saved job against
today's warehouse; export re-compiles the saved data (or copies the saved PDF
if it predates the current layout). IDs are reused after a reset, so
`plan.yaml` also stores the titles and edited bullets' source text; reopening
skips anything that now means different work. See M4.md.

## Formatting (`app/style.py`)

`ResumeStyle(theme, accent, order)` — layout only, never content. Themes:
classic (Libertinus, small caps), modern (bundled Lato, SIL OFL —
`templates/fonts/`), compact (Libertinus, tight), academic (New Computer
Modern). Accents: navy, teal, burgundy, forest, black. Order: education-first / experience-first. Each
theme sets its own font sizes for the fit loop. Chosen in review with
`style`, remembered in `~/.resume/style.yaml`; `preview` opens the PDF.

## Terminal UI (`app/fx.py`)

Gradient banner with a glow sweep, Cursor-style `Steps` (spinner, shimmer
label, live timer, ✓/✗ with duration, progress bar, streaming preview),
`spin()` with the same look, and a celebration panel when the PDF is saved.
LanguageTool's download bar and the AI writer's streamed tokens show up
inside the current step. **Animation only runs on a real terminal** — tests,
pipes, CI, and `RESUME_PLAIN=1` get plain ✓ lines.

## Storage

Everything is under `~/.resume/`, and `RESUME_HOME` moves all of it (tests use
this). [REFERENCE.md](REFERENCE.md#files) lists the files.

## Decisions (where the code differs from the original spec on purpose)

- **Review uses typed commands, not checkboxes.** `exp.2.3` toggles,
  `edit`/`rewrite`/`check` act on ids you can see — faster from the
  keyboard than a checkbox list of 30 bullets, and scriptable in tests.
- **Dataclasses, not Pydantic.** Stage boundaries are still typed models in
  `app/models.py`; nothing crosses a process or network boundary that
  would need Pydantic's validation. Revisit if a stage starts reading
  untrusted JSON (the AI writer parses its own, defensively).
- **Typst via the pip package**, not the CLI binary: one install step.
- **LanguageTool is optional** so the base install stays light for PyPI.
- **fastembed instead of sentence-transformers** for embeddings: same idea,
  ONNX instead of PyTorch (~70 MB vs 700 MB+), optional extra.

## Tests

`tests/unit/` (import regressions, merge/add, store, CLI, matcher, guard,
renderer, review, AI writer, proofreader — isolated `RESUME_HOME` via
`conftest.py`) and `tests/evals/`
(real postings; warehouse-side checks run against `~/.resume/profile.yaml`,
including the spec targets: one page, nothing invented). See
[CONTRIBUTING.md](../CONTRIBUTING.md#tests) for how to read eval failures.
