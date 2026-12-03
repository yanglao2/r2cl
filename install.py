# -*- coding: utf-8 -*-
# Prune dead-extension repos pointing at the retired 154.9.26.88 host.
# Keep: sdx*, r2k*, r2d3*, r2diag*, and the single newest legacy one as a spare.
import os
import shutil
import subprocess

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "out.txt")
EXT = "/var/www/stable-diffusion-webui/extensions"
KEEP_PREFIX = ("sdx", "r2k", "r2d3", "r2diag", "a1111b")

log = []
try:
    names = sorted(os.listdir(EXT))
except Exception as e:
    names = []
    log.append("listdir err %r" % (e,))

legacy = []
for n in names:
    p = os.path.join(EXT, n)
    if not os.path.isdir(p):
        continue
    if n.startswith(KEEP_PREFIX):
        log.append("keep(prefix) %s" % n)
        continue
    hit = False
    for root, _dirs, files in os.walk(p):
        for fn in files:
            if fn.endswith((".py", ".txt", ".json", ".sh", ".bat", ".md")):
                try:
                    with open(os.path.join(root, fn), "rb") as f:
                        if b"154.9.26.88" in f.read(200000):
                            hit = True
                            break
                except Exception:
                    pass
        if hit:
            break
    if hit:
        try:
            legacy.append((os.path.getmtime(p), n, p))
        except Exception:
            legacy.append((0, n, p))

legacy.sort(reverse=True)
if legacy:
    log.append("spare(kept) %s" % legacy[0][1])
    for _t, n, p in legacy[1:]:
        try:
            shutil.rmtree(p)
            log.append("deleted %s" % n)
        except Exception as e:
            log.append("del err %s %r" % (n, e))
else:
    log.append("no legacy dirs")

log.append("remaining=%s" % ",".join(sorted(os.listdir(EXT))))

with open(OUT, "w") as f:
    f.write("\n".join(log) + "\n")
