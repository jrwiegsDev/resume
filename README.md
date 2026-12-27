# Resume

My resume, kept as code. One YAML file holds two versions, general and political. [RenderCV](https://github.com/rendercv/rendercv) turns each into a PDF, and GitHub Actions builds both and publishes the general one on every push to `main`.

**Latest PDF:** [jrwportfolio.com/resume](https://www.jrwportfolio.com/resume)

## Why

My resume used to live in a Word document. Every change meant editing it, exporting a PDF and uploading that PDF everywhere it was linked. Now there is one source file with its full history in git, and one link that always serves the newest build.

## How it works

| Piece | What it does |
|---|---|
| `Joe_Wiegert_CV.yaml` | All of the content for both versions (experience, projects, skills, education) plus the layout settings |
| `build.py` | Picks the content for one version, puts the sections in that version's order, and runs RenderCV |
| `pyproject.toml`, `uv.lock` | Pin RenderCV 2.8 so every build uses exactly the same version |
| `.github/workflows/build.yml` | On every push to `main`: build both versions, so a mistake in either one fails the run, then save the general PDF as a workflow artifact and publish it to a new GitHub Release marked latest |

Each release attaches the general PDF as `Joe_Wiegert_Resume.pdf`, so this URL always downloads the newest build:

```
https://github.com/jrwiegsDev/resume/releases/latest/download/Joe_Wiegert_Resume.pdf
```

`jrwportfolio.com/resume` redirects to it.

## Two versions, one file

A line with no label goes in both versions. A line labeled `general:` or `political:` goes only in that one, so shared facts are updated once:

```yaml
highlights:
  - This bullet is in both.
  - general: This bullet is only in the general resume.
summary:
  general: Short version.
  political: Full version.
```

`section_order` at the top of the file sets the order of the sections in each version.

## Building it locally

Requires [uv](https://docs.astral.sh/uv/).

```
uv run build.py general
uv run build.py political
```

Each command saves `joe-wiegert-resume.pdf` in `~/Career/resume/general/` or `~/Career/resume/political/`, opens it, and says whether the local copy matches GitHub. If the build fails, the last good PDF is left alone. Add `--output <path>` to save the PDF somewhere else and skip the other steps.

I run them through two shell functions in `~/.zshrc`, `create-resume-g` and `create-resume-p`, which work from any folder.

## License

The build setup is under the [MIT License](LICENSE). The resume content itself is mine.
