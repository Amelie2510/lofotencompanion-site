# Venture OS: trail of work

Newest first. Venture OS sessions add 3-5 lines at the end of a session (date, done, open, package ID) and keep only the latest ~10 entries. The Venture OS morning run reads this file. See "Venture OS" in [AGENTS.md](../AGENTS.md).

## 2026-12-10 - AP-LOF-015
- Done: `.github/workflows/tests.yml` runs `tests/check_index.py` and `tests/check_mobile.js` (Playwright 1.63.0, Chromium) on every pull request to `main`; no secrets, `contents: read`. Both tests green locally.
- Open: check "Tests / site-tests" green on the pull request; after the merge make `site-tests` a required check in a ruleset for `main` (user, Settings > Rules).

## 2026-12-10 - AP-LOF-002 share preview and search basics
- Done: Open Graph and Twitter card tags on all four pages, `og-image.png` (1200 × 630, made by `tests/make_og_image.py` from the app's 512 px Play Store icon), `robots.txt`, `sitemap.xml`, `tests/check_seo.py`.
- Open: share texts for privacy and terms are provisional; the meta descriptions of privacy and terms are still cut off mid-word (own package); test a real share preview once merged and live.

## 2026-12-10 - AP-LOF-011
- Done: privacy policy (`privacy/index.html`, effective 10 December 2026) now says Today asks for the nearest weather area by name and "Ready for no signal" downloads the photos of saved places, and that the one-day server log can show both.
- Open: date = merge day if merged later; app privacy screen follows with AP-LOF-012; Play Data safety questions (OSM tiles shared, app activity) with Amelie.

## 2026-12-09 - set up (no package)
- Done: `AGENTS.md` with the section "Venture OS", this file, `.worktreeinclude`, `.claude/worktrees/` in `.gitignore`.
- Open: nothing from this change.
