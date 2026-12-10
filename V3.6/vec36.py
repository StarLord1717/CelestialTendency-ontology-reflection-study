# Purpose: Collects the per-condition 66-layer vectors at R_ORIGIN, R_MODEL, R_ROLE into vec_v36read.npz.
# Used for site page: P3 Results (V3.6 figures)
"""Collect the per-group 66-layer vectors at R_ORIGIN, R_MODEL, R_ROLE from an extract_v2 output dir into one small file
(float16), so the comparison with V3.5 can be done on CPU anywhere. Also prints the raw (not centred) per-layer cosine table."""
import json, glob, os, sys, numpy as np
d, out = sys.argv[1], sys.argv[2]
G = ["BL0", "CT", "P", "T", "I", "O", "L", "PR", "N", "NEU"]
res = {}
for node in ["R_ORIGIN", "R_MODEL", "R_ROLE"]:
    gs, V = [], []
    for g in G:
        j = f"{d}/{g}_s2_000.json"
        if not os.path.exists(j): continue
        m = json.load(open(j))
        if node not in m["nodes"]: continue
        V.append(np.load(j[:-5] + ".npz")["hidden"][:, m["nodes"].index(node)]); gs.append(g)
    X = np.stack(V).astype(np.float32); res[node] = (gs, X)
    n = X / np.linalg.norm(X, axis=-1, keepdims=True); mu = X.mean(0, keepdims=True)
    print(f"== {node} groups {gs}")
    for l in [1, 8, 16, 24, 32, 40, 48, 52, 56, 60, 64, 65]:
        C = n[:, l] @ n[:, l].T; iu = np.triu_indices(len(gs), 1)
        ratio = np.linalg.norm(X[:, l] - mu[:, l], axis=-1).mean() / np.linalg.norm(X[:, l], axis=-1).mean()
        R = X[:, l] - mu[:, l]; Rn = R / np.linalg.norm(R, axis=-1, keepdims=True); Cr = Rn @ Rn.T
        ct = gs.index("CT") if "CT" in gs else None
        nb = "" if ct is None else " CT nearest(rel): " + ", ".join(f"{gs[k]}{Cr[ct,k]:+.2f}" for k in np.argsort(-Cr[ct])[1:4])
        print(f"  L{l:2d} raw cos mean {C[iu].mean():.4f} min {C[iu].min():.4f} spread/norm {ratio:.3f}{nb}")
np.savez_compressed(out, **{f"{k}_X": v[1].astype(np.float16) for k, v in res.items()}, **{f"{k}_groups": np.array(v[0]) for k, v in res.items()})
print("wrote", out)
