"""12 Deleted file on a disk image: Sleuth Kit's fls lists directory entries (deleted ones marked *), icat
reads an inode's data blocks, which ext2 leaves in place after deletion."""
import re
from common import pub, sh, step, show, done, find_flag

img = pub("12", "disk.img")
show("fsstat", " | ".join(l for l in sh(f"fsstat {img}").splitlines() if re.match(r"(File System Type|Volume Name|Last Written)", l)))
step("fls -r: full listing (deleted entries carry '*')")
print("    " + sh(f"fls -r {img}").strip().replace("\n", "\n    "))
deleted = sh(f"fls -r -d -p {img}")
show("fls -r -d -p (deleted only, full paths)", deleted.strip())
ino = re.search(r"\* (\d+)(?:\(realloc\))?:\s+(\S+plan\.txt)", deleted).group(1)
step(f"istat {ino}: not allocated, but its block pointers are still there")
print("    " + "\n    ".join(l for l in sh(f"istat {img} {ino}").splitlines() if re.match(r"(Not Allocated|size|File Modified|Direct Blocks)", l) or l.strip().isdigit()))
data = sh(f"icat {img} {ino}")
show("icat", data.strip())
step("bash_history agrees: the user deleted it")
show(".bash_history", sh(f"icat {img} $(fls -r {img} | grep -oP '(\\d+)(?=:\\s+\\.bash_history)')").split())
done(find_flag(data))
