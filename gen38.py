"""vLLM 生成 → gen38.jsonl。可重跑：已完成的 id 會跳過。"""
import json, os, sys
from vllm import LLM, SamplingParams
M = "allenai/Olmo-3-32B-Think-SFT"
MAXTOK = int(os.environ.get("MAXTOK", 3000))
P = [json.loads(l) for l in open("prompts38.jsonl")]
done = set()
if os.path.exists("gen38.jsonl"):
    done = {json.loads(l)["id"] for l in open("gen38.jsonl")}
P = [x for x in P if x["id"] not in done]
print("todo:", len(P), flush=True)
if not P: sys.exit(0)
llm = LLM(model=M, dtype="bfloat16", max_model_len=8192, gpu_memory_utilization=0.90, seed=0)
sp = SamplingParams(temperature=0.7, top_p=0.9, max_tokens=MAXTOK)   # 與官方相同 temperature 0.7、top_p 0.9；不設每筆 seed，否則相同提示會得到相同輸出
outs = llm.generate([x["prompt"] for x in P], sp)
with open("gen38.jsonl", "a") as f:
    for x, o in zip(P, outs):
        c = o.outputs[0]
        x2 = {k: v for k, v in x.items()}
        x2.update(text=c.text, finish=c.finish_reason, ntok=len(c.token_ids))
        f.write(json.dumps(x2) + "\n")
print("gen done", flush=True)
