# Purpose: Splits vec_v37.npz into vec_v37_part1-3.npz (each under 400 MB).
# Used for site page: P3 Results (V3.7 figures)
"""Split vec_v37.npz into parts that each stay under the 400 MB bridge limit (all vectors kept).
Usage: python vec37split.py out_v37/vec_v37.npz [parts=3]
Writes vec_v37_part1.npz, vec_v37_part2.npz, ... next to the input and prints each size."""
import sys, os, numpy as np
src = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 3
v = np.load(src); keys = sorted(v.files)
size = os.path.getsize(src)
for i in range(n):
    part = keys[i::n]                                  # interleave so every part has a similar size
    out = src.replace(".npz", f"_part{i+1}.npz")
    np.savez_compressed(out, **{k: v[k] for k in part})
    mb = os.path.getsize(out) / 1e6
    print(f"{out}: {len(part)} vectors, {mb:.0f} MB" + ("   <-- over 400 MB, rerun with more parts" if mb > 400 else ""))
print(f"source {size/1e6:.0f} MB, {len(keys)} vectors")
