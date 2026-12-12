"""16 Audio steganography: look at the spectrogram (ffmpeg draws it, tesseract reads the text), then pull the
least significant bit of every sample and XOR the bytes with the key the picture showed."""
import re
import wave
import numpy as np
from PIL import Image
from common import pub, sh, workdir, step, show, done, find_flag

wav = pub("16", "transmission.wav")
w = wave.open(str(wav))
show("format", f"{w.getnchannels()} channel, {w.getsampwidth() * 8}-bit, {w.getframerate()} Hz, {w.getnframes() / w.getframerate():.1f} s")
d = workdir()
step("Spectrogram 2.5-15.5 kHz (ffmpeg showspectrumpic), threshold, OCR with tesseract")
sh(f"ffmpeg -loglevel error -y -i {wav} -lavfi 'showspectrumpic=s=1600x400:legend=0:color=intensity:scale=log:start=2500:stop=15500:drange=60' {d}/spec.png")
im = np.array(Image.open(d / "spec.png").convert("L")).astype(float)
Image.fromarray(np.where(im > np.percentile(im, 85), 0, 255).astype("uint8")).resize((800, 200)).save(d / "spec_bw.png")
text = sh(f"tesseract {d}/spec_bw.png - --psm 7 2>/dev/null").strip()
show("spectrogram text", text)
key = re.search(r"KEY:\s*(\S+)", text).group(1).encode()
step("LSB of each 16-bit sample, 8 bits per byte (MSB first), XOR with the key")
w.rewind()
samples = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
bits = samples[:8 * 64] & 1
raw = bytes(int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8))
plain = bytes(c ^ key[i % len(key)] for i, c in enumerate(raw))
show("decoded", plain.split(b"\n")[0])
done(find_flag(plain))
