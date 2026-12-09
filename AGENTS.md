# AGENTS.md

Rules for AI coding agents in this repo: the public website of Lofoten Companion (lofotencompanion.com, GitHub Pages).

## Venture OS

This repo belongs to the venture `lofoten-companion` in Venture OS (`Amelie2510/venture-os`).

- Venture OS runs work on a branch `ap/<package-id>` and open the pull request themselves. Merging stays with the user. Never push to `main`.
- Commits and PR titles name the package ID when there is one (e.g. `AP-LOF-001: ...`).
- At the end of every session add 3-5 lines at the top of [docs/venture-os.md](docs/venture-os.md): date, what is done, what is open, package ID. Keep only the latest ~10 entries; older ones are in the Git history.
- State files (if any) describe only the current state (target: 150 lines). Finished work drops out.
- Parallel work (worktrees on the Mac): the session renames its branch at the start to `ap/<package-id>` or `fix/<name>`. One package = one branch = one place: whoever starts it notes "In Arbeit: Cloud" or "In Arbeit: Mac" in the Venture OS issue or `BACKLOG.md`; the other place leaves the package alone.
- `.worktreeinclude` copies only `.env` into a worktree (this repo has none).
- Never put keys or personal data in this repo; it is public.
