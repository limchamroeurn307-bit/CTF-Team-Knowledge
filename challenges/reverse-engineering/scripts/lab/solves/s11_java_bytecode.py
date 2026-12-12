"""11 Java bytecode: unzip the jar and read Checker.class with javap. The array DATA is built in <clinit>;
check() computes ((c * 3 + i) ^ 0x55) per character. Invert it."""
import re
import tempfile
from common import pub, sh, step, show, done, find_flag

jar = pub("11", "checker.jar")
d = tempfile.mkdtemp()
show("jar contents", sh(f"cd {d} && unzip -o -q {jar} && find . -type f | sort").split())
step("javap -c -p: the check() loop")
dis = sh(f"javap -c -p -constants -cp {d} Checker 2>/dev/null")
chk = dis.split("static boolean check")[1].split("public static void main")[0]
print("    " + "\n    ".join(l.strip() for l in chk.splitlines() if re.search(r"(iconst_3|imul|iadd|bipush|ixor|iaload|charAt)", l)))
step("static {} fills DATA: each element = (index push, value push, iastore)")
clinit = dis.split("static {};")[1]
pushes = re.findall(r"(?:iconst_(\d)|bipush\s+(-?\d+)|sipush\s+(-?\d+))", clinit)
vals = [int(a or b or c) for a, b, c in pushes]
n = vals[0]                                            # first push = array length (newarray)
data = [vals[1 + 2 * i + 1] for i in range(n)]       # then (index, value) pairs
show("DATA", data[:8] + ["..."])
flag = "".join(chr(((v ^ 0x55) - i) // 3) for i, v in enumerate(data))
show("check", sh(f"java -jar {jar} '{flag}' 2>/dev/null").strip())
done(find_flag(flag))
