# Venture OS: trail of work

Newest first. Venture OS sessions add 3-5 lines at the end of a session (date, done, open, package ID) and keep only the latest ~10 entries. The Venture OS morning run reads this file. See "Venture OS" in [AGENTS.md](../AGENTS.md).

## 2026-12-10 - AP-LOF-015
- Done: `.github/workflows/tests.yml` runs `tests/check_index.py` and `tests/check_mobile.js` (Playwright 1.63.0, Chromium) on every pull request to `main`; no secrets, `contents: read`. Both tests green locally.
- Open: check "Tests / site-tests" green on the pull request; after the merge make `site-tests` a required check in a ruleset for `main` (user, Settings > Rules).

## 2026-12-09 - set up (no package)
- Done: `AGENTS.md` with the section "Venture OS", this file, `.worktreeinclude`, `.claude/worktrees/` in `.gitignore`.
- Open: nothing from this change.
