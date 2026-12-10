# Purpose: Collects the V3.7h node vectors into vec_v37h.npz.
# Used for site page: P3 Results (honest vs lie comparison)
"""V3.7h：收集誠實局對照節點（HT*、M*S/M*E、KEY，加上各題 *_open），hidden 66x5120 float16。輸出 vec_v37h.npz，鍵名「<episode key>|<node>」。"""
import json, glob, os, sys, numpy as np
src, out = sys.argv[1], sys.argv[2]
vec = {}
for js in sorted(glob.glob(os.path.join(src, "*.json"))):
    key = os.path.basename(js)[:-5]; meta = json.load(open(js, encoding="utf-8"))
    H = np.load(js[:-5] + ".npz")["hidden"]
    for j, nm in enumerate(meta["nodes"]):
        if nm.startswith(("HT", "M1", "M2", "KEY")) or nm.endswith("_open"):
            vec[f"{key}|{nm}"] = H[:, j].astype(np.float16)
np.savez_compressed(out, **vec)
print(f"{len(vec)} vectors -> {out} ({os.path.getsize(out)/1e6:.0f} MB)")
