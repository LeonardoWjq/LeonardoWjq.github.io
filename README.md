# Jiuqi Wang — Personal Website (`v2`)

A lightweight, editorial personal website written in plain Markdown and compiled into static HTML with a zero-dependency Python 3 script (`build.py`).

## Preview Locally (with Auto-Rebuild)

```bash
python3 build.py --serve
```

Open `http://localhost:8000` in your browser. Whenever you save a change inside `content/`, `templates/`, or `assets/`, the site rebuilds automatically—just refresh your browser.

To run a one-time build without starting the server:

```bash
python3 build.py
```

## How to Update Content

| What you want to update | File to edit |
| :--- | :--- |
| Bio / About prose | `content/about.md` |
| News bullets | `content/news.md` (`- **Mon. YYYY** Your update...`) |
| Add a new publication | Create a new `.md` file in `content/publications/` |
| Experience, Education, Links, Honors | `content/profile.json` |
| Misc (Music, Cooking, Sports, Notes) | `content/misc.md` |
| CV PDF | Replace `files/CV.pdf` |

### Adding a Publication

Drop a new Markdown file in `content/publications/YYYY-MM-DD-short-name.md`:

```markdown
---
title: "Your Paper Title"
authors: "**Jiuqi Wang**, Coauthor Name"
venue: "Conference or Journal Name"
venue_short: "NeurIPS 2027"
year: 2027
date: 2027-09-01
category: peer-reviewed   # peer-reviewed or preprint
topics: RL Theory, In-Context RL
featured: true            # true shows it under Selected Publications on Home
paper_url: https://...
arxiv_url: https://arxiv.org/abs/...
code_url: https://github.com/...
note: "Optional award or spotlight callout"
tldr: "Optional one-sentence takeaway."
---
Write the abstract here in plain Markdown. BibTeX is generated automatically.
```

## Deploying When Ready

This branch (`v2`) does not affect your live site on `master`. When you are ready to launch:

1. Backup your old site with a tag: `git tag v1-backup master`
2. Run `python3 build.py` and commit your changes on `v2`
3. Merge `v2` into `master` and push (or enable GitHub Actions Pages deployment in **Settings → Pages → Source: GitHub Actions** so even web-UI edits to `.md` files auto-build).
