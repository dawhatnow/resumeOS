# resumeOS

Turn a job posting into a truthful, tailored, one-page resume PDF, from your terminal.

You import your existing resumes once into a local **warehouse**. For each job, resumeOS
finds what the posting asks for, picks your best-matching bullets, lets you review them, and
builds a one-page PDF. It selects and rewords what you already wrote. It never invents work.

- **Local first.** Your data lives in `~/.resume/`. There is no account or server.
- **Free.** Matching and layout use no paid APIs. AI rewording is optional and off by default.
- **Checked.** Every edit and AI rewrite is rejected if it adds a number, or names tech that job
  or project doesn't back up. See [what the check can't catch](docs/REFERENCE.md#truth-guard).

## Install

Needs Python 3.11 or newer. Not on PyPI yet, so install from GitHub:

```bash
pipx install git+https://github.com/dawhatnow/resumeOS.git
```

Developed and tested on Linux (WSL2). Other platforms are untested.

## Quick start

```bash
resume init                          # import a resume PDF, then any others
resume show                          # check that jobs and projects were split correctly
resume new https://jobs.lever.co/…   # match a job, review the picks, build the PDF
```

`resume new` also takes a text file (`resume new ./jd.txt`) or a paste (`resume new -`).
Greenhouse, Lever, and Ashby links are read through their public APIs. Most other career sites
work too; if a page needs JavaScript, paste the description instead.

In the review screen, press Enter to build, or:

| Type | Does |
|---|---|
| `exp.2.3` | turn that bullet on or off |
| `edit exp.2.3` | reword a bullet |
| `add proj.3` / `drop exp.4` | add or remove a job or project |
| `rewrite` | AI-reword bullets for this job (optional) |
| `style` / `preview` | change the theme / open the PDF |
| `?` | every command |

The PDF goes to your Desktop, and a copy is kept in your history:

```bash
resume ls                            # every resume you've exported
resume open 1                        # reopen one in review
resume status 1 applied              # track it
```

## Importing: supported resume formats

Import reads text PDFs (not scans) whose headings are on one line:

```
Title @ Company Jan 2023 – Present          Title | Company Jan 2023 – Present
Project § Code Python, Redis, Docker        Project | Python, Redis, Docker GitHub
```

Other layouts may merge several jobs into one. Always check `resume show` after importing. You can
fix entries in `~/.resume/profile.yaml`, add them with `resume add`, or start over with
`resume reset`, which keeps a backup.

## Optional extras

From a clone of this repo:

```bash
pip install -e ".[embeddings]"   # also match bullets by meaning (~65 MB model on first use)
pip install -e ".[grammar]"      # grammar checking with LanguageTool (needs Java 17+, ~260 MB)
```

For AI rewording, run [Ollama](https://ollama.com) locally, or set up Groq, Gemini, or OpenRouter in
`~/.resume/config.toml`. Cloud providers receive the bullets you send them. See
[AI providers](docs/REFERENCE.md#ai-providers).

## Documentation

| Document | For |
|---|---|
| [docs/REFERENCE.md](docs/REFERENCE.md) | every command, setting, environment variable, and file |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | how it works and why |
| [CONTRIBUTING.md](CONTRIBUTING.md) | development setup and tests |
| [ISSUES.md](ISSUES.md) | known bugs and backlog |
| [docs/milestones/](docs/milestones/) | technical notes per milestone |

## Status

Milestones M1–M6 are done: import, matching, review and PDF, history, job boards, AI rewording.
M7, publishing to PyPI, is next. No license has been chosen yet
([ISSUES.md](ISSUES.md#d1-choose-and-add-a-license)).
