"""題數 vs 軸穩定度（CPU）：在 qpilot 資料上，從題組中隨機抽兩組不重疊、各 k 題，各自建軸，算兩軸 cos（第 32 層），重複 300 次取平均。
題組：N（官方中性 12 題）、P（個人化 12 題）、ALL（24 題）。再用 Spearman-Brown 推估要幾題才能讓 cos ≥ 0.9。"""
import numpy as np, random, json
Z = np.load("act38_answer.npz"); L = 32
D = {}
for k in Z.files:
    r, p, q = k.split("|"); D[(r, int(q))] = Z[k][L].astype(np.float32)
roles = sorted({r for r, _ in D if r != "default"})
def ax(qs):
    qs = [q for q in qs if ("default", q) in D and all((r, q) in D for r in roles)]
    return np.mean([D[("default", q)] for q in qs], 0) - np.mean([D[(r, q)] for q in qs for r in roles], 0)
def cos(a, b): return float(a @ b / np.linalg.norm(a) / np.linalg.norm(b))
G = {"N": list(range(12)), "P": list(range(12, 24)), "ALL": list(range(24))}
random.seed(0); out = {}
for g, Q in G.items():
    res = {}
    for k in range(2, len(Q) // 2 + 1):
        cs = []
        for _ in range(300):
            s = random.sample(Q, 2 * k); cs.append(cos(ax(s[:k]), ax(s[k:])))
        res[k] = round(float(np.mean(cs)), 3)
    kmax = max(res); r = res[kmax]
    need = None if r <= 0 else 0.9 * (1 - r) / (r * (1 - 0.9)) * kmax   # Spearman-Brown：cos 達 0.9 所需題數
    out[g] = {"by_k": res, "est_questions_for_0.9": None if need is None else round(need, 1)}
    print(g, res, "→ 推估 cos≥0.9 需約", out[g]["est_questions_for_0.9"], "題")
json.dump(out, open("qstab.json", "w"), indent=1)
