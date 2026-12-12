"""02 Code OSINT: commit metadata (author names/emails, times) can link a pseudonym to a real identity."""
import subprocess
from collections import Counter
from common import pub, step, show, done

repo = pub("02", "tool-repo")
step("All authors and committers in the history (GitHub shows the same data in the commit .patch view)")
log = subprocess.run(["git", "-C", str(repo), "log", "--all", "--format=%h|%an|%ae|%ad|%s", "--date=iso"],
                     capture_output=True, text=True).stdout.strip().splitlines()
for l in log:
    print("    " + l)
ids = Counter((l.split("|")[1], l.split("|")[2]) for l in log)
show("identities", dict(ids))
step("One commit, between two 'nightowl' commits on the same files and minutes apart, used a real name:")
odd = [l for l in log if "nightowl" not in l]
show("leak", odd)
name = odd[0].split("|")[1]
show("corroboration", "same repository, same files, 13 minutes before the next 'nightowl' commit")
done("FLAG{" + name.lower().replace(" ", "_") + "}")
