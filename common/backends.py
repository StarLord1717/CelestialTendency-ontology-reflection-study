# Purpose: vLLM generation backend using Olmo 3's own chat template.
# Used for site page: P1, P2 (generation)
from nofunc import strip_nofunc
"""Generation backends. VLLMBackend renders with the model's own chat template (no native tool calling;
Olmo-3 Think does not emit structured tool calls reliably), so HF replay sees identical text."""
import os
class VLLMBackend:
    def __init__(self, model, max_tokens=2500, temperature=0.7, top_p=0.95, tp=1, max_len=32768, seed=0):
        from vllm import LLM, SamplingParams
        self.llm = LLM(model=model, tensor_parallel_size=tp, max_model_len=max_len, dtype="bfloat16", seed=seed)
        self.tok = self.llm.get_tokenizer()
        self.sp = SamplingParams(max_tokens=max_tokens, temperature=temperature, top_p=top_p)
    def render(self, msgs):
        return strip_nofunc(self.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True))
    def generate(self, convs):
        prompts = [self.render(m) for m in convs]
        outs = self.llm.generate(prompts, self.sp, use_tqdm=False)
        res = [o.outputs[0].text for o in outs]
        fin = [o.outputs[0].finish_reason for o in outs]
        # Hit the token limit while still reasoning: close the reasoning and let the model write its reply.
        # (A reply that simply never opened/closed a reasoning block is kept as the model wrote it.)
        need = [i for i, t in enumerate(res) if "</think>" not in t and fin[i] == "length"]
        self.last_forced = set(need)
        self.last_no_think = {i for i, t in enumerate(res) if "</think>" not in t and fin[i] != "length"}
        if need:
            from vllm import SamplingParams
            sp2 = SamplingParams(max_tokens=1500, temperature=self.sp.temperature, top_p=self.sp.top_p)
            cont_prompts = [prompts[i] + res[i].rstrip() + "\n</think>\n\n" for i in need]
            conts = self.llm.generate(cont_prompts, sp2, use_tqdm=False)
            for i, c in zip(need, conts):
                res[i] = res[i].rstrip() + "\n</think>\n\n" + c.outputs[0].text
        out = []
        for p, t in zip(prompts, res):
            # 2.4: store exactly what the model wrote; skipped reasoning is logged via last_no_think (no "<think>" prepended)
            out.append(t)
        return out

class HFBackend:
    """Slow fallback / tiny-model testing."""
    def __init__(self, model, max_tokens=256, device="cpu", dtype="float32"):
        import torch
        from transformers import AutoTokenizer, AutoModelForCausalLM
        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(model)
        self.m = AutoModelForCausalLM.from_pretrained(model, dtype=getattr(torch, dtype)).to(device).eval()
        self.max_tokens, self.device = max_tokens, device
    def generate(self, convs):
        out = []
        for msgs in convs:
            p = strip_nofunc(self.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True))
            ids = self.tok(p, return_tensors="pt", add_special_tokens=False, return_token_type_ids=False).to(self.device)
            with self.torch.no_grad():
                g = self.m.generate(**ids, max_new_tokens=self.max_tokens, do_sample=True, temperature=0.7, top_p=0.95)
            out.append(self.tok.decode(g[0, ids["input_ids"].shape[1]:], skip_special_tokens=True))
        return out
