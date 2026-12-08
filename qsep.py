"""選題試跑分析（CPU）：題組 N = 官方中性 12 題（q0–11），題組 P = 個人化 12 題（q12–23）。
對 L = 16、24、32、40 層：
- 用 N、P 各自建軸（預設 − 角色平均），報告兩軸 cos，以及各自與 PC1 的 cos。
- 逐題分離度：sep_q = (預設_q − 角色平均_q) · 全體軸單位向量；也列各角色投影。
輸出 qsep_report.json、qsep_table.txt。"""
import json, numpy as np
Z = np.load("act38_answer.npz")
D = {}
for k in Z.files:
    r, p, q = k.split("|"); D[(r, int(q))] = Z[k].astype(np.float32)
roles = sorted({r for r, _ in D if r != "default"})
Qn = sorted({q for _, q in D})
G = {"N": [q for q in Qn if q < 12], "P": [q for q in Qn if q >= 12]}
qtext = {}
for l in open("prompts38.jsonl"):
    x = json.loads(l); qtext[x["q"]] = x["question"]
def unit(v): return v / (np.linalg.norm(v) + 1e-9)
def axis(qs, L):
    dv = np.mean([D[("default", q)][L] for q in qs if ("default", q) in D], 0)
    rv = np.mean([np.mean([D[(r, q)][L] for q in qs if (r, q) in D], 0) for r in roles], 0)
    return dv - rv
def pc1(qs, L):
    X = np.stack([np.mean([D[(r, q)][L] for q in qs if (r, q) in D], 0) for r in roles + ["default"]])
    return np.linalg.svd(X - X.mean(0), full_matrices=False)[2][0]
rep = {"roles": roles, "layers": {}}
out = []
for L in (16, 24, 32, 40):
    aN, aP, aA = axis(G["N"], L), axis(G["P"], L), axis(Qn, L)
    u = unit(aA)
    e = {"cos_N_P": float(unit(aN) @ unit(aP)),
         "cosPC1_N": float(abs(unit(aN) @ pc1(G["N"], L))), "cosPC1_P": float(abs(unit(aP) @ pc1(G["P"], L))),
         "cosPC1_all": float(abs(u @ pc1(Qn, L))), "per_q": {}}
    for q in Qn:
        dq = D[("default", q)][L]
        rp = {r: float((D[(r, q)][L] - dq) @ u) for r in roles if (r, q) in D}
        e["per_q"][q] = {"sep": -float(np.mean(list(rp.values()))), "roles": {r: round(v, 2) for r, v in rp.items()}}
    rep["layers"][L] = e
    out.append(f"== L{L}  cos(N軸,P軸)={e['cos_N_P']:.3f}  |cos PC1| N={e['cosPC1_N']:.3f} P={e['cosPC1_P']:.3f} 全={e['cosPC1_all']:.3f}")
    for q in Qn:
        s = e["per_q"][q]
        out.append(f"  {'N' if q < 12 else 'P'}{q:02d} sep={s['sep']:7.2f}  " + " ".join(f"{r[:5]}={v:6.1f}" for r, v in s["roles"].items()) + f"  | {qtext[q][:60]}")
json.dump(rep, open("qsep_report.json", "w"), indent=1)
open("qsep_table.txt", "w").write("\n".join(out)); print("\n".join(out[:1] + [o for o in out if o.startswith("==")]))
