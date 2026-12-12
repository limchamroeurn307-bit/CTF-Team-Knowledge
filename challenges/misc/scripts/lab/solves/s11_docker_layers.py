"""11 Docker image layers: an image is a stack of tar layers. A file deleted in a later layer (whiteout
`.wh.<name>`) still exists in the earlier layer that added it."""
import io
import json
import tarfile
from common import pub, step, show, done, find_flag

img = tarfile.open(pub("11", "webapp.tar"))
manifest = json.load(img.extractfile("manifest.json"))[0]
config = json.load(img.extractfile(manifest["Config"]))
show("tags", manifest["RepoTags"])
step("Build history (docker history --no-trunc shows the same)")
for h in config["history"]:
    print(f"    {h['created']}  {h['created_by']}")
flag = None
step("Files per layer")
for i, layer in enumerate(manifest["Layers"], 1):
    lt = tarfile.open(fileobj=io.BytesIO(img.extractfile(layer).read()))
    names = [m.name for m in lt.getmembers() if m.isfile()]
    print(f"    layer {i}: {names}")
    for n in names:
        if "/.wh." in n:
            print(f"      whiteout: {n} hides {n.replace('.wh.', '')} in the final image")
        elif n.endswith(".env"):
            content = lt.extractfile(n).read().decode()
            show(f"  layer {i} {n}", content.strip())
            flag = flag or find_flag(content)
done(flag)
