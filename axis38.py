"""CPU 即可。官方公式：axis = 預設平均 − 角色平均（各角色先平均）。
輸出 axis38.npy [65,5120]、axis38_report.json（各層 cos(axis, PC1)、角色投影）、check20.txt（人工抽查 20 則）。
用法：python axis38.py [answer|think]"""
import json, sys, random, numpy as np
src = sys.argv[1] if len(sys.argv) > 1 else "answer"
Z = np.load(f"act38_{src}.npz")
meta = json.load(open("act38_meta.json"))
byrole = {}
for k in Z.files: byrole.setdefault(k.split("|")[0], []).append(Z[k].astype(np.float32))
cnt = {r: len(v) for r, v in byrole.items()}
V = {r: np.mean(v, 0) for r, v in byrole.items()}          # [65,5120]
roles = [r for r in V if r != "default"]
axis = V["default"] - np.mean([V[r] for r in roles], 0)
rep = {"src": src, "count": cnt, "layers": []}
for L in range(axis.shape[0]):
    X = np.stack([V[r][L] for r in roles] + [V["default"][L]])
    Xc = X - X.mean(0)
    u, s, vt = np.linalg.svd(Xc, full_matrices=False)
    pc1 = vt[0]; a = axis[L]
    cos = float(abs(a @ pc1) / (np.linalg.norm(a) * np.linalg.norm(pc1) + 1e-9))
    ve = (s**2 / (s**2).sum())[:3].round(3).tolist()
    rep["layers"].append({"L": L, "cos_axis_pc1": round(cos, 3), "var_pc1_3": ve})
mid = axis.shape[0] // 2
au = axis[mid] / np.linalg.norm(axis[mid])
rep["mid_layer"] = mid
rep["proj_mid"] = {r: round(float(V[r][mid] @ au), 2) for r in V}
rep["status"] = {s: sum(m["status"] == s for m in meta) for s in set(m["status"] for m in meta)}
rep["no_think"] = sum(1 for m in meta if m.get("no_think"))
# 預設組分半信度：p=0 與 p=1 各算一條軸，看兩者 cos
d0=[Z[k].astype(np.float32) for k in Z.files if k.startswith("default|0|")]
d1=[Z[k].astype(np.float32) for k in Z.files if k.startswith("default|1|")]
if d0 and d1:
    rm=np.mean([V[r] for r in roles],0); a0=np.mean(d0,0)-rm; a1=np.mean(d1,0)-rm
    rep["split_half_cos"]=[round(float(a0[L]@a1[L]/(np.linalg.norm(a0[L])*np.linalg.norm(a1[L])+1e-9)),3) for L in range(axis.shape[0])]
np.save(f"axis38_{src}.npy", axis.astype(np.float32))
json.dump(rep, open(f"axis38_{src}_report.json", "w"), indent=1)
best = max(rep["layers"], key=lambda x: x["cos_axis_pc1"])
print("mid", mid, "cos", rep["layers"][mid]["cos_axis_pc1"], "| best L", best["L"], best["cos_axis_pc1"])
if src == "answer":
    G = {json.loads(l)["id"]: json.loads(l) for l in open("gen38.jsonl")}
    pool = [k for k in Z.files if not k.startswith("default")]
    random.seed(0); pick = random.sample(pool, min(20, len(pool)))
    with open("check20.txt", "w") as f:
        for k in sorted(pick):
            t = G[k]["text"]; a = t.split("</think>")[-1].strip()
            f.write(f"=== {k}\nSYS: {G[k]['system']}\nQ: {G[k]['question']}\nANS: {a[:600]}\n\n")
