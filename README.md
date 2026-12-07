# Markdown resume template

Edit [`resume.md`](resume.md) and generate a clean, single-column US Letter PDF with selectable text. The sample candidate, employers, and accomplishments are fictional.

[View the generated sample PDF](resume.pdf)

To make your own copy, select **Use this template** on GitHub. Choose your copy’s visibility before adding personal contact details.

## Build locally

With [uv](https://docs.astral.sh/uv/getting-started/installation/) installed, run from the repo root:

```sh
uv run --locked python convert.py
```

To use different paths:

```sh
uv run --locked python convert.py path/to/resume.md path/to/resume.pdf
```

Use `#` for your name, a paragraph for contact details, `##` for sections, `###` for roles, and flat `-` lists for accomplishments. Put dates in an italic paragraph directly below a role. Bold, italics, inline code, HTTP(S) links, and `mailto:` links work. The template is designed for Western Latin text and does not support images, tables, or nested lists.

## GitHub Actions

On a push to `main`, the workflow builds `resume.pdf` with the same command and commits it back to `main` if the bytes changed. Make edits in `resume.md`, not in the generated PDF. If a ruleset blocks the GitHub Actions bot from pushing to `main`, the build will succeed but the publish step will fail.
