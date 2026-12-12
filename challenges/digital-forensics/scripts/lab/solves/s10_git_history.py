"""10 Git history: a secret removed in a later commit is still in the history."""
from common import pub, workdir, copy, sh, step, show, done, find_flag

w = workdir()
repo = copy(pub("10", "repo"), w)
step("Current files show only a placeholder")
show("config.env", (repo / "config.env").read_text())
step("Full history with patches, all branches (git log -p --all)")
log = sh("git log --oneline --all", cwd=repo)
print("    " + log.strip().replace("\n", "\n    "))
patch = sh("git log -p --all -- config.env", cwd=repo)
removed = [l for l in patch.splitlines() if l.startswith("-DB_PASS") or l.startswith("+DB_PASS")]
print("    " + "\n    ".join(removed))
step("Also worth checking: git reflog, git stash list, git fsck --lost-found (dangling objects)")
done(find_flag(patch))
