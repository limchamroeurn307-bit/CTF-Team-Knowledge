"""39 Timing side channel: the check sleeps after each correct character, so the right next
character makes the reply measurably slower. Recover the token one character at a time."""
import time
from common import Remote, step, show, done, find_flag

r = Remote(6039)
r.recvline()


def timed(guess):
    t0 = time.perf_counter()
    r.ask("check " + guess)
    return time.perf_counter() - t0


known = ""
step("For each position: time every hex digit (best of 2 runs); the slowest one is correct")
for pos in range(8):
    times = {}
    for ch in "0123456789abcdef":
        times[ch] = min(timed((known + ch).ljust(8, "x")) for _ in range(2))
    ch = max(times, key=times.get)
    known += ch
    print(f"    pos {pos}: '{ch}' {times[ch] * 1000:.0f} ms (next best {sorted(times.values())[-2] * 1000:.0f} ms)")
res = r.ask("check " + known)
show("token", known)
show("server", res)
done(find_flag(res))
