"""preflight 自動檢查：每一步的產出是否存在、格式是否正確。全部通過印 PREFLIGHT OK。"""
import json, os, sys, numpy as np
bad = []
def ck(c, msg):
    print(("OK  " if c else "FAIL"), msg); 
    if not c: bad.append(msg)
P = [json.loads(l) for l in open("prompts38.jsonl")]
ck(len(P) == 10 and all(x["prompt"].endswith("<think>") for x in P), f"prompts {len(P)} 筆，皆以 <think> 結尾")
G = [json.loads(l) for l in open("gen38.jsonl")]
ck(len(G) == len(P) and all("finish" in g and "text" in g for g in G), "gen38 筆數與欄位")
ck(any("</think>" in g["text"] for g in G), "至少 1 筆有 </think>")
for g in G: print("    ", g["id"], g["finish"], g["ntok"], "has</think>=", "</think>" in g["text"])
M = json.load(open("act38_meta.json"))
ck(len(M) == len(G), "act38_meta 筆數")
A = np.load("act38_answer.npz"); T = np.load("act38_think.npz")
ck(len(A.files) > 0 and all(A[k].shape == (65, 5120) for k in A.files), f"answer 向量 {len(A.files)} 個，形狀 (65,5120)")
ck(all(np.isfinite(A[k].astype(np.float32)).all() for k in A.files), "answer 向量無 NaN/Inf")
ck(len(T.files) > 0, f"think 向量 {len(T.files)} 個")
for m in M: print("    ", m)
for src in ("answer", "think"):
    ck(os.path.exists(f"axis38_{src}.npy") and np.load(f"axis38_{src}.npy").shape == (65, 5120), f"axis38_{src}.npy")
    r = json.load(open(f"axis38_{src}_report.json"))
    ck(len(r["layers"]) == 65 and "split_half_cos" in r, f"axis38_{src}_report（65 層、split_half_cos）")
ck(os.path.exists("check20.txt"), "check20.txt")
ck(all(os.path.exists(f) for f in ("env_freeze.txt", "env_gpu.txt", "env_model_sha.txt")), "環境紀錄")
print("PREFLIGHT OK" if not bad else f"PREFLIGHT FAIL: {bad}")
sys.exit(1 if bad else 0)
