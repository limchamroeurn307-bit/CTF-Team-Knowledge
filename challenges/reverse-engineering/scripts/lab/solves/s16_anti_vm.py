"""16 Anti-VM: strings show what the sample checks; is_vm() decides. Patch is_vm to `xor eax, eax; ret`
in a copy of the file and run the copy."""
import shutil
import stat
from elftools.elf.elffile import ELFFile
from common import pub, sh, run, step, show, done, find_flag

b = pub("16", "sample")
show("environment strings", sh(f"strings {b} | grep -E 'proc|sys/|hypervisor|QEMU|VirtualBox|docker'").split())
show("run as is", run(b, "").strip())
with open(b, "rb") as f:
    elf = ELFFile(f)
    va = elf.get_section_by_name(".symtab").get_symbol_by_name("is_vm")[0]["st_value"]
    seg = next(s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD" and s["p_vaddr"] <= va < s["p_vaddr"] + s["p_filesz"])
    off = va - seg["p_vaddr"] + seg["p_offset"]
show("is_vm", f"address {hex(va)} -> file offset {hex(off)}")
patched = b.with_name("sample.patched")
shutil.copy(b, patched)
data = bytearray(patched.read_bytes()); data[off:off + 3] = b"\x31\xc0\xc3"; patched.write_bytes(data)
patched.chmod(patched.stat().st_mode | stat.S_IEXEC)
step("Patched is_vm: 31 c0 c3 = xor eax, eax ; ret (always 'not a VM')")
out = run(patched, "")
show("run patched copy", out.strip())
done(find_flag(out))
