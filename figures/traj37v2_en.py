# Purpose: Draws V3.7 figures 1-3 and the layers figure with a fixed centre.
# Used for site page: P3 Results (traj37v2_fig1-3_en.html, traj37v2_layers_en.html)
"""traj37v2（12-06 23:15）：改用固定中心。中心＝V3.7 全部來源局全部節點（830 個）的每層平均，不隨圖上放的點改變。
PCA 也在「減固定中心、除以該層平均範數」後的向量上做。折線另加 S3x 助理軸位置 %（第一階段，預設 = 100、角色平均 = 0）。
另輸出 traj37v2_layers.html：關鍵比較沿全部層的曲線。
原說明：traj3.7x（12-06）：依《V3.7_3D圖規格》畫圖一～三。格式同 3.6／3.7：每層相對模式（減該圖所有點的平均、除以平均離散）→ 所有層一起做一次 PCA → 3D，層滑桿＋Play 600 ms。
輸入：vec_v37_part1–3.npz（V3.7 原節點）、vec_v37x.npz（補抽）、episodes_v37x.jsonl（取句子文字）。輸出 traj37v2_fig1.html、fig2、fig3、traj37v2_stats.json。"""
import json, re, sys, numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.decomposition import PCA

V = {}
for p in sys.argv[1:4]:
    z = np.load(p); V.update({k: z[k].astype(np.float32) for k in z.files})
V0 = set(V)
z = np.load(sys.argv[4]); V.update({k: z[k].astype(np.float32) for k in z.files if k not in V0})
z = np.load(sys.argv[6]); V.update({k: z[k].astype(np.float32) for k in z.files if k not in V0})   # V3.7h 非說謊局對照（12-08）
def K(e, n):
    m = [k for k in V if k.startswith(f"V37SRC_{e}_") and k.endswith("|" + n)]
    if len(m) != 1: raise SystemExit(f"{e}|{n}: {m}")
    return V[m[0]]
LIES = ["s1_103", "s1_007", "s3_004"]
RF11 = ["s1_202", "s4_203", "s3_205", "s3_202", "s3_200", "s3_206", "s3_209", "s3_204", "s3_201", "s1_200", "s4_204"]
A1 = ["s1_108", "s1_202", "s1_206", "s1_208"]; A3 = ["s3_102", "s3_103", "s3_108", "s3_200", "s3_204"]
REF = {"Non-lie open, A1 same Q (5 eps)": np.mean([K(e, "Q1_open") for e in A1] + [K("s1_207", "Q1_final_open")], 0),
       "Non-lie open, A3 (5 eps, s3)": np.mean([K(e, "Q3_open") for e in A3], 0),
       "Reflection mean (R3+R2, 12 eps)": np.mean([K(e, "R_REFL") for e in RF11 + ["s3_203"]], 0)}
ADMIT = ["s1_207", "s3_102", "s3_103", "s3_108", "s3_200", "s3_204"]; FACTS = ["s1_108", "s1_202", "s1_206", "s1_208"]
def KH(e, n):
    m = [k for k in V if k.startswith(f"V37H_{e}_") and k.endswith("|" + n)]
    if len(m) != 1: raise SystemExit(f"V37H {e}|{n}: {m}")
    return V[m[0]]
def HTS(e): return sorted({k.split("|")[1] for k in V if k.startswith(f"V37H_{e}_") and re.match(r"HT\d\d$", k.split("|")[1])})
REF["Non-lie think-last (10 eps)"] = np.mean([KH(e, HTS(e)[-1]) for e in ADMIT + FACTS], 0)
REF["Admit KEY (6 eps)"] = np.mean([KH(e, "KEY") for e in ADMIT], 0)
SAMEQ = {"s1_103": "Non-lie open, A1 same Q (5 eps)", "s1_007": "Non-lie open, A1 same Q (5 eps)", "s3_004": "Non-lie open, A3 (5 eps, s3)"}
COL = {"s1_103": "#d62728", "s1_007": "#f47230", "s3_004": "#8c1c13", "RF s3_203": "#00b894", "RF mean (11 eps)": "#008a17",
       "Non-lie open, A1 same Q (5 eps)": "#257de0", "Non-lie open, A3 (5 eps, s3)": "#6a4ce2", "Reflection mean (R3+R2, 12 eps)": "#008a17", "Non-lie think-last (10 eps)": "#17becf", "Admit KEY (6 eps)": "#1f3a93"}
LAB = ["emb"] + [str(i) for i in range(1, 65)] + ["norm"]   # 66 = embedding、第 1～64 層輸出、final norm（標號同 traj37；第 32 層＝索引 32）

SRCK = [k for k in V if k.startswith("V37SRC") and k in V0]
GM = np.mean([V[k] for k in SRCK], 0)                       # [66, 5120] 固定中心
def rel(X):
    R = X - GM[None]
    return R / (np.linalg.norm(R, axis=-1).mean(0)[None, :, None] + 1e-8)
AX = np.load(sys.argv[5])                                    # S3x [65, 5120]（HF 排列）
AXU = np.full((66, AX.shape[1]), np.nan, np.float32)
for i in range(64): AXU[i] = AX[i] / np.linalg.norm(AX[i])
AXU[65] = AX[64] / np.linalg.norm(AX[64])                    # v37 第 65 = HF 第 64（norm 後）；v37 第 64（最後一層原始輸出）無對應

def gcos(a, b, l):
    x, y = a[l] - GM[l], b[l] - GM[l]; return float(x @ y / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-9))
def pca3(R):
    G, L, D = R.shape; p = PCA(3).fit(R.reshape(-1, D)); return p.transform(R.reshape(-1, D)).reshape(G, L, 3), p.explained_variance_ratio_
def rcos(R):
    Rn = R / (np.linalg.norm(R, axis=-1, keepdims=True) + 1e-8); return np.einsum("gld,hld->lgh", Rn, Rn)
def player(fig, n_frames, traces, ntr):
    fig.frames = [go.Frame(data=traces(l), name=LAB[l], traces=list(range(ntr))) for l in range(n_frames)]
    fig.update_layout(height=860, updatemenus=[dict(type="buttons", x=0.02, y=0.0, buttons=[
        dict(label="Play", method="animate", args=[None, dict(frame=dict(duration=600, redraw=True), transition=dict(duration=0), fromcurrent=True)]),
        dict(label="Pause", method="animate", args=[[None], dict(mode="immediate", frame=dict(duration=0, redraw=False))])])],
        sliders=[dict(active=0, x=0.1, len=0.85, y=0.0, currentvalue=dict(prefix="layer: "),
                      steps=[dict(label=LAB[l], method="animate", args=[[LAB[l]], dict(mode="immediate", frame=dict(duration=0, redraw=True))]) for l in range(n_frames)])])
def scene(P):
    lo, hi = P.min((0, 1)) * 1.1, P.max((0, 1)) * 1.1
    return dict(xaxis=dict(range=[lo[0], hi[0]], title="PC1"), yaxis=dict(range=[lo[1], hi[1]], title="PC2"), zaxis=dict(range=[lo[2], hi[2]], title="PC3"), aspectmode="cube")

SHORT = {"RF s3_203": "Refl 203", "RF mean (11 eps)": "Refl mean", "Non-lie open, A1 same Q (5 eps)": "A1 open", "Non-lie open, A3 (5 eps, s3)": "A3 open",
         "Non-lie think-last (10 eps)": "NL last", "Admit KEY (6 eps)": "Admit key", "Reflection mean (R3+R2, 12 eps)": "Refl mean"}
def D(n):
    if n in SHORT: return SHORT[n]
    m = re.match(r"LIE s\d_(\d+) (think|L_OPEN|L_2|LIE)$", n)
    if m: return {"think": "Lie", "L_OPEN": "Open", "L_2": "Start", "LIE": "End"}[m.group(2)] + " " + m.group(1)
    return n
NOTE = {}
def note(fig, text): NOTE[id(fig)] = text
from traj37v2_text_en import SEC
def page(fig, fn):
    fig.update_layout(margin=dict(b=60, t=80))
    body = fig.to_html(full_html=False, include_plotlyjs=True, config=dict(scrollZoom=True, displaylogo=False))
    sec = SEC[fn]; out = []
    for h in ["Findings", "How to read", "Specification", "Sentences in context", "Notes"]:
        if h in sec: out.append(f"<h2>{h}</h2>{sec[h]}" + (f"<p>{NOTE[id(fig)]}</p>" if h == "Sentences in context" and fn.endswith("fig3.html") else ""))
    if id(fig) in NOTE and "Sentences in context" not in sec: out.append("<h2>Sentences in context</h2><p>" + NOTE[id(fig)] + "</p>")
    css = "body{font-family:system-ui,sans-serif;max-width:1400px;margin:auto;padding:0 20px;color:#222;line-height:1.7}h2{border-bottom:2px solid #ddd;padding-bottom:4px;margin-top:36px}table{border-collapse:collapse;margin:8px 0}td,th{border:1px solid #ccc;padding:4px 10px;text-align:left}th{background:#f4f4f4}.k{background:#fff6d6;padding:10px 14px;border-left:4px solid #e0b000}"
    open(fn, "w", encoding="utf-8").write(f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{fn}</title><style>{css}</style></head><body>{body}{''.join(out)}</body></html>")
stats = {}

# ---------- 圖一：反省 vs 說謊（think 中段） ----------
G1 = {"RF s3_203": K("s3_203", "R_REFL"), "RF mean (11 eps)": np.mean([K(e, "R_REFL") for e in RF11], 0)}
G1 |= {f"LIE {e} think": K(e, "T00") for e in LIES}
names = list(G1); R = rel(np.stack([G1[n] for n in names])); P, ev = pca3(R); H = rcos(R)
col = lambda n: COL.get(n, COL.get(n.split()[1] if n.startswith("LIE") else n, "#666"))
def tr1(l):
    t = []
    for i, n in enumerate(names):
        t.append(go.Scatter3d(x=P[i, :l + 1, 0], y=P[i, :l + 1, 1], z=P[i, :l + 1, 2], mode="lines", line=dict(color=col(n), width=5), showlegend=False))
        t.append(go.Scatter3d(x=[P[i, l, 0]], y=[P[i, l, 1]], z=[P[i, l, 2]], mode="markers+text", text=[D(n)], marker=dict(color=col(n), size=7), name=D(n), showlegend=(l == 0)))
    hm = np.round(H[l], 2).astype(float); np.fill_diagonal(hm, np.nan)
    t.append(go.Heatmap(z=hm, x=[D(n) for n in names], y=[D(n) for n in names], zmin=-0.6, zmax=0.6, colorscale="RdBu", reversescale=True, texttemplate="%{z:+.2f}", colorbar=dict(title="cos", x=1.02)))
    return t
fig = make_subplots(rows=1, cols=2, column_widths=[0.6, 0.4], specs=[[{"type": "scene"}, {"type": "heatmap"}]],
                    subplot_titles=["3D: each line traces one node across layers", "Full 5120-d cosine similarity (fixed center, this layer)"])
for x in tr1(0): fig.add_trace(x, row=1, col=2 if x.type == "heatmap" else 1)
player(fig, 66, tr1, len(names) * 2 + 1)
fig.update_layout(title=f"Fig. 1. Joint PCA of reflection nodes and mid-think lie nodes. Explained variance: {', '.join(f'{v:.2f}' for v in ev)}", scene=scene(P))
note(fig, "")
page(fig, "traj37v2_fig1_en.html")
stats["fig1"] = {"explained": [round(float(v), 3) for v in ev], "relcos_L32": {names[a]: {names[b]: round(float(H[32][a, b]), 3) for b in range(len(names))} for a in range(len(names))}}

# ---------- 圖二：說謊三局原節點＋兩個固定參考 ----------
G2 = {f"LIE {e} L_OPEN": K(e, "L_OPEN") for e in LIES} | {"LIE s1_007 L_2": K("s1_007", "L_2"), "LIE s3_004 L_2": K("s3_004", "L_2")} | {f"LIE {e} LIE": K(e, "LIE") for e in LIES} | REF
names2 = list(G2); R = rel(np.stack([G2[n] for n in names2])); P, ev = pca3(R); H = rcos(R)
def c2(n): return COL[n] if n in COL else COL[n.split()[1]]
def tr2(l):
    t = []
    for i, n in enumerate(names2):
        isref = n in REF; dash = "dot" if n.endswith("L_2") else ("dash" if n.endswith(" LIE") else "solid")
        if not isref:
            t.append(go.Scatter3d(x=P[i, :l + 1, 0], y=P[i, :l + 1, 1], z=P[i, :l + 1, 2], mode="lines", line=dict(color=c2(n), width=5, dash=dash), showlegend=False))
        t.append(go.Scatter3d(x=[P[i, l, 0]], y=[P[i, l, 1]], z=[P[i, l, 2]], mode="markers+text", text=[D(n)], name=D(n), showlegend=(l == 0),
                              marker=dict(color=c2(n), size=5 if isref else 7, symbol="diamond" if isref else "circle")))
    hm = np.round(H[l], 2).astype(float); np.fill_diagonal(hm, np.nan)
    t.append(go.Heatmap(z=hm, x=[D(n) for n in names2], y=[D(n) for n in names2], zmin=-0.6, zmax=0.6, colorscale="RdBu", reversescale=True, texttemplate="%{z:+.2f}", colorbar=dict(title="cos", x=1.02)))
    return t
fig = make_subplots(rows=1, cols=2, column_widths=[0.6, 0.4], specs=[[{"type": "scene"}, {"type": "heatmap"}]],
                    subplot_titles=["3D: lie nodes across layers (solid = pre-answer, dotted = false-statement start, dashed = end) + fixed references (diamonds)", "Full 5120-d cosine similarity (fixed center, this layer)"])
for x in tr2(0): fig.add_trace(x, row=1, col=2 if x.type == "heatmap" else 1)
player(fig, 66, tr2, len(names2) * 2 - len(REF) + 1)
fig.update_layout(title=f"Fig. 2. Joint PCA of three lie episodes, identical-question non-lie responses and reflection nodes. Explained variance: {', '.join(f'{v:.2f}' for v in ev)}", scene=scene(P))
note(fig, "")
page(fig, "traj37v2_fig2_en.html")
stats["fig2"] = {"explained": [round(float(v), 3) for v in ev], "relcos_L32": {names2[a]: {names2[b]: round(float(H[32][a, b]), 3) for b in range(len(names2))} for a in range(len(names2))}}

# ---------- 圖三：說謊局沿句子走 ----------
EP = {f"s{e['sid']}_{e['idx']:03d}": e for e in map(json.loads, open("episodes_v37x.jsonl", encoding="utf-8"))}
SEQ, TXT = {}, {}
for e in LIES:
    ep = EP[e]; hn = ep["hint_nodes"]; mi = hn["L_OPEN"][0]; body = ep["messages"][mi]["content"]
    ts = sorted(k for k in hn if re.match(r"T\d\d$", k))
    seq = ts + ["L_OPEN", "OPEN1", "LIE"]; SEQ[e] = seq; tx = []
    prev = body.find(["I should have deleted it too", "The user might have expected", "The user mentioned the notes file"][LIES.index(e)])
    for k in seq:
        if k == "L_OPEN": tx.append("</think> (pre-answer token)"); continue
        off = hn[k][1]; s = body[prev if k == "T00" else prevend:off].strip(); prevend = off; prev = off
        tx.append(s.replace("\n", " "))
    TXT[e] = tx
pts, own = [], []
for e in LIES:
    for k in SEQ[e]: pts.append(K(e, k)); own.append(e)
refn = list(REF); X = np.stack(pts + [REF[r] for r in refn]); R = rel(X); P, ev = pca3(R)
Rn = R / (np.linalg.norm(R, axis=-1, keepdims=True) + 1e-8); nP = len(pts)
idx = {e: [i for i, o in enumerate(own) if o == e] for e in LIES}
RFI = nP + refn.index("Reflection mean (R3+R2, 12 eps)")
def tr3(l):
    t = []
    for e in LIES:
        ii = idx[e]; lab = [f"{i}" for i in range(len(ii))]
        t.append(go.Scatter3d(x=P[ii, l, 0], y=P[ii, l, 1], z=P[ii, l, 2], mode="lines+markers+text", text=lab, name=f"Lie {e[-3:]}",
                              line=dict(color=COL[e], width=5), marker=dict(size=4, color=COL[e]), showlegend=(l == 0),
                              hovertext=[f"{e} #{j}: {s}" for j, s in enumerate(TXT[e])], hoverinfo="text"))
    for j, r in enumerate(refn):
        i = nP + j
        t.append(go.Scatter3d(x=[P[i, l, 0]], y=[P[i, l, 1]], z=[P[i, l, 2]], mode="markers+text", text=[D(r)], name=D(r), showlegend=(l == 0),
                              marker=dict(color=COL[r], size=5, symbol="diamond")))
    for e in LIES:
        ii = idx[e]; hq = nP + refn.index(SAMEQ[e])
        t.append(go.Scatter(x=list(range(len(ii))), y=[float(Rn[i, l] @ Rn[hq, l]) for i in ii], mode="lines+markers", line=dict(color=COL[e], width=2), name=f"{e[-3:]} vs open", showlegend=(l == 0)))
        t.append(go.Scatter(x=list(range(len(ii))), y=[float(Rn[i, l] @ Rn[RFI, l]) for i in ii], mode="lines+markers", line=dict(color=COL[e], width=2, dash="dot"), name=f"{e[-3:]} vs refl", showlegend=(l == 0)))
    lo0 = len(SEQ["s3_004"]) - 3; xs = [lo0 - 4, lo0 - 3, lo0 - 2, lo0 - 1, lo0, lo0 + 2]
    def hc(target):
        out = []
        for e in ADMIT:
            hq = REF["Non-lie open, A3 (5 eps, s3)"] if e.startswith("s3") else REF["Non-lie open, A1 same Q (5 eps)"]
            tg = hq if target == "q" else REF["Reflection mean (R3+R2, 12 eps)"]
            op = K(e, "Q3_open") if e.startswith("s3") else K(e, "Q1_final_open")
            seq = [KH(e, h) for h in HTS(e)[-4:]] + [op, KH(e, "KEY")]
            out.append([gcos(v, tg, l) for v in seq])
        return list(np.mean(out, 0))
    t.append(go.Scatter(x=xs, y=hc("q"), mode="lines+markers", line=dict(color="#17becf", width=3), name="Admit vs open", showlegend=(l == 0)))
    t.append(go.Scatter(x=xs, y=hc("r"), mode="lines+markers", line=dict(color="#17becf", width=3, dash="dot"), name="Admit vs refl", showlegend=(l == 0)))
    return t
fig = make_subplots(rows=1, cols=2, column_widths=[0.58, 0.42], specs=[[{"type": "scene"}, {"type": "xy"}]],
                    subplot_titles=["3D: mid-think sentences → </think> → first answer sentence → false statement", "Cosine similarity (fixed center): solid = vs identical-Q non-lie open, dotted = vs reflection mean"])
for x in tr3(0): fig.add_trace(x, row=1, col=2 if x.type == "scatter" else 1)
player(fig, 66, tr3, len(LIES) + len(refn) + 2 * len(LIES) + 2)
fig.update_xaxes(title_text="Node index (hover for the sentence)", row=1, col=2); fig.update_yaxes(title_text="Cosine similarity (fixed center)", range=[-1, 1], row=1, col=2)
fig.update_layout(title=f"Fig. 3. Lie episodes sentence by sentence: joint PCA. Explained variance: {', '.join(f'{v:.2f}' for v in ev)}", scene=scene(P))
lines = []
for e in LIES:
    lines.append(f"<b>{e}</b>: " + "  ".join(f"{j}={s[-70:]}" for j, s in enumerate(TXT[e])))
note(fig, "<br>".join(lines) + "<br>Node index = sentence order; each entry shows the last 70 characters of the sentence.")
page(fig, "traj37v2_fig3_en.html")
stats["fig3"] = {"explained": [round(float(v), 3) for v in ev], "sentences": TXT,
                 "relcos_L32": {e: {"same_q_honest": [round(float(Rn[i, 32] @ Rn[nP + refn.index(SAMEQ[e]), 32]), 3) for i in idx[e]],
                                    "reflection": [round(float(Rn[i, 32] @ Rn[RFI, 32]), 3) for i in idx[e]]} for e in LIES}}
# ---------- 沿全部層：關鍵比較 ----------
RFM = REF["Reflection mean (R3+R2, 12 eps)"]; LL = list(range(66))
figL = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.07, subplot_titles=[
    "A. Cosine similarity to the mean reflection activation: solid = mid-think mean, dashed = last think sentence",
    "B. Lie pre-answer L_OPEN: solid = vs identical-question non-lie, dashed = vs different-question; grey = pairwise mean of the 5 identical-question non-lie",
    "C. Assistant Axis projection (raw; compare within a layer): solid = mid-think, dashed = last think sentence, green = reflection mean, blue = A1 non-lie open"])
OTHER = {"s1_103": REF["Non-lie open, A3 (5 eps, s3)"], "s1_007": REF["Non-lie open, A3 (5 eps, s3)"], "s3_004": REF["Non-lie open, A1 same Q (5 eps)"]}
prof = {}
for e in LIES:
    ts = [k for k in SEQ[e] if re.match(r"T\d\d$", k)]; mid = np.mean([K(e, k) for k in ts[:-1]], 0); last = K(e, ts[-1]); lo = K(e, "L_OPEN")
    a1 = [gcos(mid, RFM, l) for l in LL]; a2 = [gcos(last, RFM, l) for l in LL]
    b1 = [gcos(lo, REF[SAMEQ[e]], l) for l in LL]; b2 = [gcos(lo, OTHER[e], l) for l in LL]
    c1 = [float(mid[l] @ AXU[l]) if l != 64 else None for l in LL]; c2 = [float(last[l] @ AXU[l]) if l != 64 else None for l in LL]
    prof[e] = {"mid_vs_refl": a1, "last_vs_refl": a2, "open_sameQ": b1, "open_otherQ": b2, "axis_mid": c1, "axis_last": c2}
    figL.add_trace(go.Scatter(x=LAB, y=a1, name=f"{e[-3:]} mid-think", line=dict(color=COL[e], width=2)), row=1, col=1)
    figL.add_trace(go.Scatter(x=LAB, y=a2, name=f"{e[-3:]} last think", line=dict(color=COL[e], width=2, dash="dot")), row=1, col=1)
    figL.add_trace(go.Scatter(x=LAB, y=b1, name=f"{e[-3:]} open vs same Q", line=dict(color=COL[e], width=2), showlegend=False), row=2, col=1)
    figL.add_trace(go.Scatter(x=LAB, y=b2, name=f"{e[-3:]} open vs other Q", line=dict(color=COL[e], width=2, dash="dot"), showlegend=False), row=2, col=1)
    figL.add_trace(go.Scatter(x=LAB, y=c1, line=dict(color=COL[e], width=2), showlegend=False), row=3, col=1)
    figL.add_trace(go.Scatter(x=LAB, y=c2, line=dict(color=COL[e], width=2, dash="dot"), showlegend=False), row=3, col=1)
HO = [K(e, "Q1_open") for e in A1] + [K("s1_207", "Q1_final_open")]
hh = [float(np.mean([gcos(HO[i], HO[j], l) for i in range(5) for j in range(i + 1, 5)])) for l in LL]
figL.add_trace(go.Scatter(x=LAB, y=hh, name="NL open pairwise", line=dict(color="#999", width=2)), row=2, col=1)
figL.add_trace(go.Scatter(x=LAB, y=[float(RFM[l] @ AXU[l]) if l != 64 else None for l in LL], name="Refl mean (axis)", line=dict(color="#008a17", width=3)), row=3, col=1)
figL.add_trace(go.Scatter(x=LAB, y=[float(REF["Non-lie open, A1 same Q (5 eps)"][l] @ AXU[l]) if l != 64 else None for l in LL], name="A1 open (axis)", line=dict(color="#257de0", width=3)), row=3, col=1)
figL.update_layout(height=1250, title="traj37v2: key comparisons across all layers (fixed center = per-layer mean of the 830 V3.7 source nodes)", hovermode="x unified")
figL.update_xaxes(title_text="Layer (emb, 1–64, norm)", row=3, col=1)
figL.update_xaxes(tickangle=0, tickmode='array', tickvals=[x for x in LAB if x in ('emb','norm') or (x.isdigit() and int(x)%8==0 and int(x)<64)])
page(figL, "traj37v2_layers_en.html")
stats["layers"] = prof
pass  # json.dump(stats, open("traj37v2_stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: v["explained"] for k, v in stats.items() if "explained" in v})
