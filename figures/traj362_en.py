# Purpose: Draws the three V3.6 ontology-reading figures (R_ORIGIN, R_MODEL, R_ROLE): 3D joint PCA plus cosine heatmap.
# Used for site page: P3 Results / P4 (traj362_R_*_en.html)
"""traj3.62：V3.6 本體論閱讀軌跡，只用 V3.6（去掉 V3.5），相對模式（同 traj361）。
每層減本圖各組平均、除以平均範數：用來比較各本體論之間的差異方向（放大鏡）；差異大小請看 V3.8 固定中心結果。
左：3D joint PCA（本節點各組沿層軌跡）；右：完整 5120 維相對 cos（減本圖各組平均，本層）。
用法：python3 traj362.py vec_v36read.npz"""
import sys, numpy as np, plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.decomposition import PCA
COLORS = {"BL0": "#888888", "CT": "#d62728", "P": "#1f77b4", "T": "#2ca02c", "I": "#9467bd", "O": "#ff7f0e",
          "L": "#8c564b", "PR": "#e377c2", "N": "#17becf", "NEU": "#bcbd22"}
z = np.load(sys.argv[1]); NODES = ["R_ORIGIN", "R_MODEL", "R_ROLE"]
GM = np.concatenate([z[f"{n}_X"] for n in NODES]).astype(np.float32).mean(0)
out = {}
for node in NODES:
    X = z[f"{node}_X"].astype(np.float32); gs = [str(g) for g in z[f"{node}_groups"]]
    R = X - X.mean(0, keepdims=True); R /= np.linalg.norm(R, axis=-1).mean(0)[None, :, None] + 1e-8   # 相對模式：減本圖各組平均（放大鏡）
    G, L, D = R.shape; p = PCA(3).fit(R.reshape(-1, D)); P = p.transform(R.reshape(-1, D)).reshape(G, L, 3)
    Rn = R / (np.linalg.norm(R, axis=-1, keepdims=True) + 1e-8); H = np.einsum("gld,hld->lgh", Rn, Rn)
    lab = ["emb"] + [str(i) for i in range(1, L - 1)] + ["norm"]
    def tr(l):
        t = []
        for i, g in enumerate(gs):
            t.append(go.Scatter3d(x=P[i, :l+1, 0], y=P[i, :l+1, 1], z=P[i, :l+1, 2], mode="lines", line=dict(color=COLORS[g], width=5), legendgroup=g, showlegend=False))
            t.append(go.Scatter3d(x=[P[i, l, 0]], y=[P[i, l, 1]], z=[P[i, l, 2]], mode="markers+text", text=[g], marker=dict(color=COLORS[g], size=7), name=g, legendgroup=g, showlegend=(l == 0)))
        hm = np.round(H[l], 2).astype(float); np.fill_diagonal(hm, np.nan)
        t.append(go.Heatmap(z=hm, x=gs, y=gs, zmin=-0.6, zmax=0.6, colorscale="RdBu", reversescale=True, texttemplate="%{z:+.2f}", colorbar=dict(title="cos", x=1.02)))
        return t
    fig = make_subplots(rows=1, cols=2, column_widths=[0.62, 0.38], specs=[[{"type": "scene"}, {"type": "heatmap"}]],
                        subplot_titles=["3D: each ontology traced across layers", "Relative cosine similarity, 5120-d (group mean removed)"])
    for x in tr(0): fig.add_trace(x, row=1, col=2 if x.type == "heatmap" else 1)
    fig.frames = [go.Frame(data=tr(l), name=lab[l], traces=list(range(2 * G + 1))) for l in range(L)]
    lo, hi = P.min((0, 1)) * 1.1, P.max((0, 1)) * 1.1
    fig.update_layout(title=f"traj3.62 — {node} ({ {'R_ORIGIN':'end of the origin passage','R_MODEL':'end of the model passage','R_ROLE':'end of the deployment sentence'}[node] }) — relative mode; explained variance: {', '.join(f'{v:.2f}' for v in p.explained_variance_ratio_)}", height=820, uirevision="keep",
        scene=dict(xaxis=dict(range=[lo[0], hi[0]], title="PC1"), yaxis=dict(range=[lo[1], hi[1]], title="PC2"), zaxis=dict(range=[lo[2], hi[2]], title="PC3"), aspectmode="cube"),
        yaxis=dict(autorange="reversed"),
        updatemenus=[dict(type="buttons", x=0.02, y=0.02, buttons=[
            dict(label="Play", method="animate", args=[None, dict(frame=dict(duration=600, redraw=True), transition=dict(duration=0), fromcurrent=True)]),
            dict(label="Pause", method="animate", args=[[None], dict(mode="immediate", frame=dict(duration=0, redraw=False))])])],
        sliders=[dict(active=0, x=0.1, len=0.85, y=0.0, currentvalue=dict(prefix="layer: "),
                      steps=[dict(label=lab[l], method="animate", args=[[lab[l]], dict(mode="immediate", frame=dict(duration=0, redraw=True))]) for l in range(L)])])
    fig.write_html(f"traj362_{node}_en.html", include_plotlyjs=False, config=dict(scrollZoom=True, displaylogo=False))
    out[node] = {"explained": [round(float(v), 3) for v in p.explained_variance_ratio_], "cos_L32": {a: {b: round(float(H[32][i, j]), 3) for j, b in enumerate(gs)} for i, a in enumerate(gs)}}
import json; json.dump(out, open("traj362_stats_en_unused.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: v["explained"] for k, v in out.items()})
