# CLAUDE.md - standing instructions for this repository

Project: FF Multi Converter (maintainer: Washington Indacochea Delgado). Current work: the modernization described in `ROADMAP.md`, on branch `pyqt6-modernization`.

## At the start of every session

1. Read `ROADMAP.md` completely (decisions, rules, phases, progress log).
2. Run `git status`, `git branch --show-current` and `git log --oneline -3`, and show the real output. The branch must be `pyqt6-modernization`. If it is not, stop and tell the maintainer.
3. Work ONLY on the phase the maintainer names in his message. If he gives no phase, ask which one.

## Non-negotiable rules

- Show REAL command output. Never say something is done, passes or works unless you ran it and saw it succeed. Say "NOT VERIFIED" for anything you could not run.
- Never describe git actions (branches, tags, commits, pushes) you did not perform. Never create, move or delete branches or tags yourself. Never force push, never `git reset --hard`, never rewrite history.
- Never commit to `master` and never merge into it. The maintainer does that.
- Do not touch `source_legacy/` and do not touch the tag `pyqt5-final`.
- Do not invent facts about Debian packages, versions or tools. Verify, or mark `# VERIFY`.
- Do not change user-visible behaviour outside what the roadmap says.
- Re-run searches (`git grep -n`) at the start of each phase. Line numbers in documents go stale.
- At the end of each phase: tick the checkboxes in `ROADMAP.md`, add one line to its progress log, commit, push, send the report in the format of ROADMAP section 3, and STOP until the maintainer says "continue".

## Environment

- The maintainer uses Windows 10, PowerShell and Python 3.11, and develops on Debian-based Linux too. Use a virtual environment (`.venv`). Prefer Python scripts over bash-only scripts, and write documentation commands that work in PowerShell and in a POSIX shell.
- Communicate in English in code, commits and documents. The maintainer writes in Spanish and English; answer in the language of his message.
