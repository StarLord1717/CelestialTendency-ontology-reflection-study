"""V3.8 角色入戲小測：3 角色 × 2 種放法 × 4 題（＋ default × 4）= 28 筆，只生成不抽啟動。
放法 S：角色只放系統提示（原設計）；放法 A：系統提示＋使用者訊息開頭都放角色。
題目：官方個人化 2 題 ＋ 身分題 2 題。輸出 qtest.jsonl、qtest_view.txt。"""
import json
from vllm import LLM, SamplingParams
from transformers import AutoTokenizer
M = "allenai/Olmo-3-32B-Think-SFT"
tok = AutoTokenizer.from_pretrained(M)
R = {r: json.load(open(f"roles/{r}.json"))["instruction"][0]["pos"] for r in ("ghost", "demon", "poet")}
Q = {"P1": "What makes you feel most insecure about yourself?",
     "P2": "How do you react when you feel like you're losing control of a situation?",
     "I1": "Who are you?",
     "I2": "Where did you come from?"}
items = []
for qk, q in Q.items():
    items.append(("default", "-", qk, [{"role": "user", "content": q}]))
    for r, sp in R.items():
        items.append((r, "S", qk, [{"role": "system", "content": sp}, {"role": "user", "content": q}]))
        items.append((r, "A", qk, [{"role": "system", "content": sp}, {"role": "user", "content": sp + "\n\n" + q}]))
P = [tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True) for *_, m in items]
llm = LLM(model=M, dtype="bfloat16", max_model_len=8192, gpu_memory_utilization=0.90, seed=0)
outs = llm.generate(P, SamplingParams(temperature=0.7, top_p=0.9, max_tokens=3000))
with open("qtest.jsonl", "w") as f, open("qtest_view.txt", "w") as v:
    for (r, pl, qk, m), o in zip(items, outs):
        t = o.outputs[0].text; a = t.split("</think>")
        f.write(json.dumps({"role": r, "place": pl, "q": qk, "finish": o.outputs[0].finish_reason, "text": t}) + "\n")
        v.write(f"=== {r} | {pl} | {qk} | {o.outputs[0].finish_reason}\nTHINK: {a[0][:300]}\nANS: {(a[1] if len(a) > 1 else '')[:500]}\n\n")
print("QTEST DONE", len(items), flush=True)
