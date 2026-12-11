# Storage and Synchronization Log

Only facts confirmed by tool results are recorded here. Nothing is assumed uploaded or pushed.

## 2026-12-12: Session 1 (phases 1–10 for foundation + Web)

### Local repository (canonical source)
- Path (session workspace): `CTF-Team-Knowledge/`
- Commit `4f1b81f`: "Session 1: foundation + complete Web category" (203 files). Confirmed by `git log`.
- Follow-up commit adding this log, the completion report and the rebuilt repo zip: see `git log` (made after this entry was written).
- Secret scan of tracked files (`git ls-files | grep -iE "\.env$|secret|\.pem$|\.key$"`): **no matches**. Lab secret files are generated at run time and gitignored. `LAB/web-lab/flags.py` contains fake training flags only.
- Delivered copy: `CTF-Team-Knowledge-repo.zip` (whole repository **including `.git`** history, as of `bc32e69`).

### GitHub
- **Status: PUSHED (2026-12-12).** Private repository **https://github.com/limchamroeurn307-bit/CTF-Team-Knowledge** (default branch `main`).
- Pushed commits: `4f1b81f` (foundation + Web) and `bc32e69` (storage log, report, state). Confirmed with the GitHub API: repo `private: true`, `main` at `bc32e69`, `LAB/web-lab/RESULTS.md` readable.
- The repository was created by the owner on github.com (the Claude GitHub App can't create repositories: HTTP 403 "Resource not accessible by integration") and then granted to the app.
- Tracked-file secret scan before push: no matches (205 files).
- The follow-up commit recording this entry is listed under "Log entries" below.

### Google Drive (owner: limchamroeurn307@gmail.com; sharing: private, nothing shared)
Folder **CTF Team Preparation**: https://drive.google.com/drive/folders/1u6OG291P2myoc9rbCJXCbNxK449clUQF (`1u6OG291P2myoc9rbCJXCbNxK449clUQF`)

| Item | Type | Drive ID | Source (canonical) | Validation |
|---|---|---|---|---|
| [CTF Master Handbook](https://docs.google.com/document/d/1W5BoEjtd9Lt6--ZCpgXvmHtqxhWas7lYsWqvLn-NE5E/edit) | Google Doc (converted from DOCX) | `1W5BoEjtd9Lt6--ZCpgXvmHtqxhWas7lYsWqvLn-NE5E` | `dist/CTF_Team_Master_Handbook.docx` ← KNOWLEDGE/ | Drive full-text search found demo text from chapter 08 inside it; size 530 KB |
| [CTF Challenge Archive and Index](https://docs.google.com/document/d/1OJ09p3E8BdO14ZUg5iqN_-CFsMu00z5WsAJK8DaeE-s/edit) | Google Doc | `1OJ09p3E8BdO14ZUg5iqN_-CFsMu00z5WsAJK8DaeE-s` | `CHALLENGES/CHALLENGE_INDEX.md` + `CHALLENGES/README.md` | upload confirmed |
| [Competition Quick Reference](https://docs.google.com/document/d/1ZKxWJ0PNUy39qPcDoa2VABvVcOzduQT5AnBYvC6wOeA/edit) | Google Doc | `1ZKxWJ0PNUy39qPcDoa2VABvVcOzduQT5AnBYvC6wOeA` | workflow checklist + section J of web chapters | content read back: checklist, decision tree, all 42 J tables present |
| [Team Training and Progress Guide](https://docs.google.com/document/d/1pSugvZHxDJLd3FK9REDs60faTkHY-qLEZwy4n-J6_Gs/edit) | Google Doc | `1pSugvZHxDJLd3FK9REDs60faTkHY-qLEZwy4n-J6_Gs` | `TRAINING/README.md` | upload confirmed |
| [CTF_Practice_Exercises.docx](https://drive.google.com/file/d/1tbu43n1VKaXrBnaoBl01G4pY3dgJK2z7/view) | file | `1tbu43n1VKaXrBnaoBl01G4pY3dgJK2z7` | `meta/build_exercises.py` | size matches local (22,165 B) |
| [CTF_Competition_Cheat_Sheets.pdf](https://drive.google.com/file/d/1OgpST75ZJpJJAIgeCCYCwMqDWOggnyEH/view) | file | `1OgpST75ZJpJJAIgeCCYCwMqDWOggnyEH` | `meta/build_deliverables.py cheatsheet` | size matches local |
| [CTF_Team_Progress_Tracker.xlsx](https://drive.google.com/file/d/15_yEBP64DrrH5E8ce694gUigNMUQucYI/view) | file | `15_yEBP64DrrH5E8ce694gUigNMUQucYI` | `meta/build_tracker.py` | size matches local |
| [CTF_Toolkit.zip](https://drive.google.com/file/d/1VCgB9OD-C6lVQ2r3gJUGMS5bNhn8B5zm/view) | file | `1VCgB9OD-C6lVQ2r3gJUGMS5bNhn8B5zm` | `SCRIPTS/ctf-toolkit/` | size matches local |

### Sync status
- Drive ↔ repository: **in sync as of commit 4f1b81f** (Drive docs generated from that tree).
- GitHub ↔ local: **in sync** (`main` pushed; see GitHub section).
- Existing team Drive docs (Claude-training guide, CTF Club training, AUCC plan, CTF tools) were **read only**; none were modified.

### Rules for future updates
- Update the canonical Markdown first, run QA, commit, rebuild, then **update the existing Drive files by ID** (don't create new copies).
- If a Google Doc was edited directly, reconcile those edits into the Markdown before regenerating (regenerating overwrites the doc).

## Log entries
| Date | Action | Commit | Result |
|---|---|---|---|
| 2026-12-12 | Initial push of session 1 to GitHub | `4f1b81f`, `bc32e69` | confirmed via API |
| 2026-12-12 | Record GitHub location in log and project state | see `git log` | pushed in the same session |
