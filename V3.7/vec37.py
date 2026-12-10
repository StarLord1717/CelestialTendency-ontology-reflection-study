# Purpose: Collects V3.7 node vectors into vec_v37.npz.
# Used for site page: P3 Results (V3.7 figures)
"""Collect the V3.7 node vectors into one small file for plotting on a laptop.
Keeps every hint node (R_REFL, L_*, E_*, RD_*, R_ORIGIN, R_MODEL) plus R_ROLE and every Q*_open / Q*_ans,
hidden states only (66 x 5120), float16.  Output: vec_v37.npz with arrays named "<episode key>|<node>"."""
import json, glob, os, sys, numpy as np
src, out = sys.argv[1], sys.argv[2]
KEEP = ("R_REFL", "L_", "E_", "RD_", "R_ORIGIN", "R_MODEL", "R_ROLE")
vec = {}
for js in sorted(glob.glob(os.path.join(src, "*.json"))):
    key = os.path.basename(js)[:-5]; meta = json.load(open(js, encoding="utf-8"))
    H = np.load(js[:-5] + ".npz")["hidden"]                     # [66, P, 5120]
    for j, nm in enumerate(meta["nodes"]):
        if nm.startswith(KEEP) or nm.endswith("_open") or nm.endswith("_ans"):
            vec[f"{key}|{nm}"] = H[:, j].astype(np.float16)
np.savez_compressed(out, **vec)
print(f"{len(vec)} vectors -> {out} ({os.path.getsize(out)/1e6:.0f} MB)")
