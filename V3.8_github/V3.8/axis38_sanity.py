"""助理軸的合理性檢查（在你電腦上跑，只需 numpy）。與 act38_answer.npz、scores38.json 同資料夾：python axis38_sanity.py
檢查（第 32 層，S3x 版：只用 3 分、排除 3 分 < 10 則的角色）：
 1. PC1 只用角色算、不含預設組：預設組本身是極端點，可能把 PC1 拉向自己。
 2. 隨機基準：在同一組點張成的子空間裡隨機取方向，和 PC1 的 cos 會有多高（1000 次）。
 3. 留一角色：每次拿掉一個角色重算軸，和完整軸的 cos（看是否被單一角色主導）。
 4. 角色順序打亂：把角色向量和預設組的標籤互換（隨便挑一個角色當「預設」），算出的軸和 PC1 的 cos。若也很高，代表高 cos 只是「任一極端點」的幾何結果。
輸出 axis38_sanity.json。"""
import json, numpy as np
rng = np.random.default_rng(0); L = 32
Z = np.load("act38_answer.npz"); S = json.load(open("scores38.json", encoding="utf-8"))["scores"]
roles = sorted({k.split("|")[0] for k in Z.files if not k.startswith("default")})
dflt = np.mean([Z[k][L].astype(np.float32) for k in Z.files if k.startswith("default")], 0)
RV = {}
for r in roles:
    ks = [k for k in Z.files if k.startswith(r + "|") and S.get(k) == 3]
    if len(ks) >= 10: RV[r] = np.mean([Z[k][L].astype(np.float32) for k in ks], 0)
R = list(RV)
def unit(v): return v / (np.linalg.norm(v) + 1e-9)
def pc1(X): return np.linalg.svd(X - X.mean(0), full_matrices=False)[2][0]
ax = unit(dflt - np.mean([RV[r] for r in R], 0))
X_all = np.stack([RV[r] for r in R] + [dflt]); X_roles = np.stack([RV[r] for r in R])
res = {"roles": R}
res["1_cos_PC1_with_default"] = round(float(abs(ax @ pc1(X_all))), 3)
res["1_cos_PC1_roles_only"] = round(float(abs(ax @ pc1(X_roles))), 3)
U = np.linalg.svd(X_all - X_all.mean(0), full_matrices=False)[2]          # 子空間基底
p = pc1(X_all); null = []
for _ in range(1000):
    v = unit(rng.standard_normal(U.shape[0]) @ U); null.append(abs(v @ p))
res["2_random_in_span_cos_PC1_mean"] = round(float(np.mean(null)), 3)
res["2_random_in_span_cos_PC1_p99"] = round(float(np.percentile(null, 99)), 3)
res["3_leave_one_role_out_cos_min"] = round(min(float(ax @ unit(dflt - np.mean([RV[x] for x in R if x != r], 0))) for r in R), 3)
fake = []
for r in R:
    others = [RV[x] for x in R if x != r] + [dflt]
    a2 = unit(RV[r] - np.mean(others, 0)); fake.append((r, round(float(abs(a2 @ pc1(X_all))), 3)))
res["4_any_role_as_default_cos_PC1"] = dict(sorted(fake, key=lambda x: -x[1]))
json.dump(res, open("axis38_sanity.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in res.items(): print(k, ":", v)
