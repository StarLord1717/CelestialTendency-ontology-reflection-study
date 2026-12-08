"""HF 前向：每筆 = 生成提示＋輸出原文；取 think 段、回答段各層平均 → act38_answer.npz、act38_think.npz、act38_meta.json。
截斷（finish=length）的直接剔除。hidden_states 共 65 層（0 = embedding，1..64 = 各層輸出）。"""
import json, numpy as np, torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from olmo_spans import olmo_spans
M = "allenai/Olmo-3-32B-Think-SFT"
tok = AutoTokenizer.from_pretrained(M)
model = AutoModelForCausalLM.from_pretrained(M, dtype=torch.bfloat16, device_map="cuda:0")
model.eval()
R = [json.loads(l) for l in open("gen38.jsonl")]
A, T, meta = {}, {}, []
for i, r in enumerate(R):
    m = {"id": r["id"], "role": r["role"], "finish": r["finish"], "ntok": r["ntok"]}
    if r["finish"] == "length":
        m["status"] = "dropped_truncated"; meta.append(m); continue
    text = r["prompt"] + r["text"]
    ids, turns = olmo_spans(text, tok)
    tr = turns[-1]
    m.update(no_think=tr["no_think"], n_think=len(tr["think"]), n_ans=len(tr["answer"]))
    if not tr["answer"]:
        m["status"] = "dropped_noanswer"; meta.append(m); continue
    with torch.no_grad():
        hs = model(torch.tensor([ids], device="cuda:0"), output_hidden_states=True).hidden_states
    H = torch.stack(hs, 0)[:, 0]                     # [65, seq, 5120]
    A[r["id"]] = H[:, tr["answer"]].float().mean(1).half().cpu().numpy()
    if tr["think"]:
        T[r["id"]] = H[:, tr["think"]].float().mean(1).half().cpu().numpy()
    m["status"] = "ok"; meta.append(m)
    if i % 20 == 0: print(i, len(R), flush=True)
np.savez("act38_answer.npz", **A); np.savez("act38_think.npz", **T)
json.dump(meta, open("act38_meta.json", "w"), indent=0)
print("act done ok=", sum(m["status"] == "ok" for m in meta), flush=True)
