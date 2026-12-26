# Reference

- [Commands](#commands)
- [Review screen](#review-screen)
- [Truth guard](#truth-guard)
- [Styles](#styles)
- [Configuration](#configuration)
- [AI providers](#ai-providers)
- [Environment variables](#environment-variables)
- [Files](#files)

## Commands

| Command | Does |
|---|---|
| `resume` | status and next steps |
| `resume init [pdf]` | import resumes, then a menu: `paste` a job, `update`, `show`, `quit` |
| `resume import <pdf>` | create the warehouse; asks before replacing an existing one |
| `resume import --merge <pdf>` | add another resume to it |
| `resume show` | print the warehouse with ids |
| `resume add experience` / `add project` | type in a job or project |
| `resume add bullet <id> [--text "…"]` | add a bullet under `exp.N` or `proj.N` |
| `resume check [--fix]` | proofread the warehouse; `--fix` steps through each issue |
| `resume reset` | clear the warehouse and keep a backup |
| `resume new <url\|file\|->` | match a job, review, build the PDF |
| `resume ls` | exported resumes, newest first |
| `resume open <app>` | reopen one in review, scored against today's warehouse |
| `resume export <app>` | put that resume on the Desktop again |
| `resume status <app> <status>` | `exported`, `applied`, `interview`, `offer`, `rejected`, `withdrawn` |

`<app>` is the number from `resume ls`, the full id, or any unique part of the id.

| Option | On | Does |
|---|---|---|
| `--yes`, `-y` | `import`, `reset` | skip the confirmation |
| `--pdf` / `--no-pdf` | `new` | go straight to review / only show the match |
| `--rewrite` | `new`, `open` | AI-reword the bullets when review opens |

`resume reset` renames `profile.yaml` to `profile.<timestamp>.bak.yaml`. To undo it, rename the backup
to `profile.yaml`. Backups are never deleted for you.

## Review screen

| Type | Does |
|---|---|
| Enter or `pdf` | proofread, then build the PDF |
| `pdf!` | build without stopping on proofreading issues |
| `exp.2.3` | turn that bullet on or off |
| `edit exp.2.3` | reword a bullet |
| `up exp.2.3` | move a bullet up |
| `add proj.3` / `drop exp.4` | add or remove a job or project |
| `rewrite`, `rewrite exp.2`, `rewrite exp.2.3` | AI-reword everything, one item, or one bullet |
| `reset exp.2.3` / `reset all` | go back to the original wording |
| `awards` | show or hide the Achievements section |
| `check` | proofread what will be printed |
| `style` | choose theme, accent colour, and section order |
| `preview` | build the PDF now and open it |
| `list`, `?`, `quit` | show everything, help, cancel |

Marks: `■` on the resume, `□` off, `✎` your edit, `✦` AI rewrite. Changes belong to this resume only.
The warehouse is not modified.

## Truth guard

A changed bullet is rejected if it:

1. contains a number the original doesn't (`10,000` and `10000` are equal);
2. names a known technology that its own job or project doesn't back up;
3. is over 30% longer than the original (shorter bullets may reach 80 characters), or over 260 characters.

AI rewrites must also keep every number and every job keyword from the original.

**It does not catch everything.** It checks digits and known technology names, not meaning. Numbers
written as words ("five million") and inflated roles ("helped build" to "led") pass. Read every change
before you approve it.

## Styles

| Theme | Look |
|---|---|
| `classic` (default) | Libertinus Serif, small-caps headings |
| `modern` | Lato sans-serif, uppercase headings, coloured name |
| `compact` | smaller margins and type; fits the most |
| `academic` | New Computer Modern, the LaTeX look |

Accents: navy, teal, burgundy, forest, black. Order: `education-first` or `experience-first`. Your last
choice is remembered. Pages are US Letter.

## Configuration

`~/.resume/config.toml` is optional. All settings:

```toml
[llm]
provider = "ollama"    # ollama | groq | gemini | openrouter | none
model = "phi3.5"       # optional; each provider has a default
timeout = 300          # optional, seconds
# base_url = "…"       # any other OpenAI-compatible server
# api_key_env = "…"    # the environment variable that holds its key

[proofread]
engine = "auto"        # auto | languagetool | basic | off

[match]
semantic = true        # false turns meaning-based matching off
```

`auto` uses LanguageTool if the `grammar` extra and Java are both installed, and otherwise an offline
word list. Meaning-based matching needs the `embeddings` extra.

**Teach it your terms.** `~/.resume/vocab/aliases.yaml` adds terms for matching:

```yaml
Kubernetes: [kube]        # an extra alias for a known term
Genesys Cloud: []         # a new term
```

`~/.resume/dictionary.txt` lists words the proofreader should accept, one per line.

## AI providers

| Provider | Key variable | Default model |
|---|---|---|
| `ollama` (default) | none; runs locally | `phi3.5`, or another installed model |
| `groq` | `GROQ_API_KEY` | `llama-3.3-70b-versatile` |
| `gemini` | `GEMINI_API_KEY` | `gemini-2.5-flash` |
| `openrouter` | `OPENROUTER_API_KEY` | `meta-llama/llama-3.3-70b-instruct:free` |

Keys are read from environment variables only, never from the config file. Providers rename models, so
set `model` if a default stops working. Only Ollama has been run live; the cloud providers are covered
by unit tests.

With Ollama your text stays on your machine. Cloud providers receive the job title, the job's keywords,
and the bullets being reworded.

## Environment variables

| Variable | Does |
|---|---|
| `RESUME_HOME` | use this folder instead of `~/.resume` |
| `RESUME_OUTPUT_DIR` | save PDFs here instead of the Desktop |
| `RESUME_LLM_PROVIDER`, `RESUME_LLM_MODEL` | override `[llm]` |
| `RESUME_PROOFREAD` | override `[proofread] engine` |
| `RESUME_SEMANTIC` | `0` turns meaning-based matching off |
| `RESUME_PLAIN` | `1` turns terminal animation off |

Without `RESUME_OUTPUT_DIR`, PDFs go to the Windows Desktop under WSL, then `~/Desktop`, then the
current folder.

## Files

Everything is under `~/.resume/`:

| Path | What |
|---|---|
| `profile.yaml` | the warehouse; safe to edit by hand |
| `profile.<timestamp>.bak.yaml` | backups from `resume reset` |
| `applications/<id>/` | one folder per exported resume |
| `config.toml`, `style.yaml` | settings, last style |
| `vocab/aliases.yaml`, `dictionary.txt` | your terms and accepted words |
| `cache/` | AI rewrites, embeddings, LanguageTool, last preview; safe to delete |

These files contain personal details in plain text. Don't commit or share them.
