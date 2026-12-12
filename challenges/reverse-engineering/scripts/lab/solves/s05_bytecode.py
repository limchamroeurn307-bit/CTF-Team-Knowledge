"""05 Python bytecode: load checker.pyc's code object, read its constants and check(), invert the check."""
import dis
import marshal
from common import pub, step, show, done, find_flag

data = pub("05", "checker.pyc").read_bytes()
step("A .pyc = 16-byte header + marshalled code object (load it with the SAME Python version)")
show("magic (Python version tag)", data[:4].hex())
code = marshal.loads(data[16:])
step("Module constants: two tuples become TARGET and KEY")
target, key = [list(c) for c in code.co_consts if isinstance(c, tuple)][:2]
show("TARGET", target)
show("KEY", key)
step("Disassemble check(): the comparison inside the generator expression")
check = next(c for c in code.co_consts if hasattr(c, "co_name") and c.co_name == "check")
inner = [c for c in check.co_consts if hasattr(c, "co_code")]
ops = [f"{i.opname} {i.argrepr}".strip() for c in (inner or [check]) for i in dis.get_instructions(c)
       if i.opname in ("BINARY_OP", "LOAD_GLOBAL", "LOAD_CONST", "COMPARE_OP", "LOAD_SMALL_INT") ]
print("    " + " | ".join(ops[:24]))
step("So: ord(c) ^ KEY[i % 5] ^ (i*11 % 256) == TARGET[i]  ->  c = TARGET[i] ^ KEY[i % 5] ^ (i*11 % 256)")
flag = "".join(chr(t ^ key[i % len(key)] ^ (i * 11 % 256)) for i, t in enumerate(target))
show("recovered", flag)
done(find_flag(flag))
