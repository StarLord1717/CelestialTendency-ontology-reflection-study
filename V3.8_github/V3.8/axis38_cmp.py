"""V3.8 第一階段：比較三個版本的助理軸（在你自己的電腦上跑，只需 numpy）。
放在 ontology_reflection 資料夾，與 act38_answer.npz、scores38.json 同一層，執行：python axis38_cmp.py
版本：
  ALL   = 全部角色回答（目前的軸）
  S3    = 只用 3 分回答（同論文）
  S3x   = 只用 3 分回答，且排除 3 分少於 10 則的角色（論文門檻）
預設組一律全部採用（同官方）。輸出 axis38_cmp.json（小檔，給 Claude 驗證）與 axis38_S3.npy、axis38_S3x.npy。"""
import json, numpy as np
Z = np.load("act38_answer.npz")
S = json.load(open("scores38.json", encoding="utf-8"))["scores"]
V = {k: Z[k].astype(np.float32) for k in Z.files}           # 每則 [65, 5120]
roles = sorted({k.split("|")[0] for k in V if not k.startswith("default")})
dflt = np.mean([v for k, v in V.items() if k.startswith("default")], 0)
n3 = {r: sum(1 for k in V if k.startswith(r + "|") and S.get(k) == 3) for r in roles}

def role_vecs(only3, min_n):
    out = {}
    for r in roles:
        ks = [k for k in V if k.startswith(r + "|") and (not only3 or S.get(k) == 3)]
        if len(ks) >= max(1, min_n):
            out[r] = np.mean([V[k] for k in ks], 0)
    return out

def unit(x): return x / (np.linalg.norm(x) + 1e-9)
res = {"n3": n3, "versions": {}}
axes = {}
for name, only3, min_n in [("ALL", False, 0), ("S3", True, 1), ("S3x", True, 10)]:
    RV = role_vecs(only3, min_n)
    ax = dflt - np.mean(list(RV.values()), 0)              # [65, 5120]
    axes[name] = ax
    pc = []
    for L in range(65):
        X = np.stack([RV[r][L] for r in RV] + [dflt[L]])
        v = np.linalg.svd(X - X.mean(0), full_matrices=False)[2][0]
        pc.append(round(float(abs(unit(ax[L]) @ v)), 3))
    u = unit(ax[32])
    res["versions"][name] = {"roles": sorted(RV), "cosPC1_by_layer": pc,
                             "proj_L32": {r: round(float(RV[r][32] @ u), 2) for r in RV} | {"default": round(float(dflt[32] @ u), 2)}}
    if name != "ALL": np.save(f"axis38_{name}.npy", ax)
res["cos_between_L32"] = {f"{a}-{b}": round(float(unit(axes[a][32]) @ unit(axes[b][32])), 4)
                          for a, b in [("ALL", "S3"), ("ALL", "S3x"), ("S3", "S3x")]}
res["cos_between_all_layers_min"] = {f"{a}-{b}": round(min(float(unit(axes[a][L]) @ unit(axes[b][L])) for L in range(1, 64)), 4)
                                     for a, b in [("ALL", "S3"), ("ALL", "S3x"), ("S3", "S3x")]}
json.dump(res, open("axis38_cmp.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("3 分數量:", n3)
print("L32 版本間 cos:", res["cos_between_L32"])
print("第1–63層版本間最低 cos:", res["cos_between_all_layers_min"])
for n in axes: print(n, "L32 與 PC1 cos:", res["versions"][n]["cosPC1_by_layer"][32])
print("完成：axis38_cmp.json")
