# Storage and Synchronization Log

Only facts confirmed by tool results are recorded here. Nothing is assumed uploaded or pushed.

## 2026-12-12: Session 1 (phases 1–10 for foundation + Web)

### Local repository (canonical source)
- Path (session workspace): `CTF-Team-Knowledge/`
- Commit `4f1b81f`: "Session 1: foundation + complete Web category" (203 files). Confirmed by `git log`.
- Follow-up commit adding this log, the completion report and the rebuilt repo zip: see `git log` (made after this entry was written).
- Secret scan of tracked files (`git ls-files | grep -iE "\.env$|secret|\.pem$|\.key$"`): **no matches**. Lab secret files are generated at run time and gitignored. `LAB/web-lab/flags.py` contains fake training flags only.
- Delivered copy: `CTF-Team-Knowledge-repo.zip` (whole repository **including `.git`** history).

### GitHub
- **Status: NOT PUSHED.** No GitHub account is linked to the session (`list_repos`: "no GitHub account linked"), so no repository was inspected, created or pushed. No URL exists yet.
- To push manually (keeps the repo private):
  ```bash
  unzip CTF-Team-Knowledge-repo.zip && cd CTF-Team-Knowledge
  gh repo create CTF-Team-Knowledge --private --source . --remote origin --push
  # or: create an empty private repo on github.com, then
  git remote add origin git@github.com:<owner>/CTF-Team-Knowledge.git && git push -u origin main
  ```
- Next storage action: after the push, record the repo URL and pushed commit here.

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
- GitHub ↔ local: **not synced** (GitHub unavailable).
- Existing team Drive docs (Claude-training guide, CTF Club training, AUCC plan, CTF tools) were **read only**; none were modified.

### Rules for future updates
- Update the canonical Markdown first, run QA, commit, rebuild, then **update the existing Drive files by ID** (don't create new copies).
- If a Google Doc was edited directly, reconcile those edits into the Markdown before regenerating (regenerating overwrites the doc).
