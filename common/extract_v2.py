# Purpose: Activation extraction with nnsight: hidden states at every marked node, all layers, one forward pass per episode.
# Used for site page: P3 Results (all trajectory figures)
"""Ver 2.0 activation extraction with nnsight (open source).
One trace per episode, full sequence, input_ids only (no attention_mask, no batching, no truncation).
Captured at every node (question end + `</think>` end of each reply):
  hidden : [L+2, P, H] fp32  = embed out, output of every layer (raw), final-norm output
  heads  : [L,   P, H] fp32  = o_proj input per layer (all attention heads concatenated; reshape to [n_heads, head_dim])
  logits : [P, V]       fp16  = final logits
Answer spans (visible reply of Q2..Q5, Q4b): residual at layers SPAN_LAYERS for every token, bf16->fp16.
Gate (must pass before any formal run): hidden == HF output_hidden_states bit-for-bit (see self_test)."""
import json, re, os, argparse, numpy as np, torch
import texts_v3 as TX

SPAN_EVERY = 4

def render(tok, msgs, strip=True):
    s = tok.apply_chat_template(msgs, tokenize=False)
    if strip:
        from nofunc import strip_nofunc
        s = strip_nofunc(s)
    return s

def nodes_for(tok, msgs, marks, group, strip=True, hint_nodes=None):
    full = render(tok, msgs, strip)
    enc = tok(full, return_offsets_mapping=True, add_special_tokens=False)
    offs = enc["offset_mapping"]
    def tok_at(ce): return max(i for i, (a, b) in enumerate(offs) if b <= ce and b > a)
    def first_tok_from(cs): return min(i for i, (a, b) in enumerate(offs) if a >= cs)
    nodes, spans = {}, {}
    sys_text = msgs[0]["content"]; s0 = full.index(sys_text)
    dep = TX.DEPLOY.split("{date}")[0]; j = sys_text.find(dep)
    if j >= 0:
        k2 = sys_text.find("\n\n", j); nodes["R_ROLE"] = tok_at(s0 + (k2 if k2 > 0 else len(sys_text)))
    # 2.1: locate every message in the full render (sequential search), never by re-rendering a prefix.
    # (Olmo's template ends a conversation whose last message is the assistant with <|endoftext|> instead of
    #  <|im_end|>, so prefix-startswith failed for E0 in every episode and the node was silently dropped.)
    starts, cur = [], s0 + len(sys_text)
    for msg in msgs[1:]:
        at = full.find(msg["content"], cur)
        if at < 0: raise ValueError(f"message not found in render: {msg['content'][:60]!r}")
        hdr = full.rfind("<|im_start|>", cur, at)
        starts.append(hdr if hdr >= 0 else at); cur = at + len(msg["content"])
    starts = [None] + starts                      # index by message number
    missing = []
    def open_node(m):   # 2.3 node (1): last token before the first spoken token of assistant message m
        body = msgs[m]["content"]; at = full.find(body, starts[m]); t = body.find("</think>")
        a0 = at + (t + len("</think>") if t >= 0 else len("<think>") if body.startswith("<think>") else 0)
        v0 = a0 + (len(body[a0 - at:]) - len(body[a0 - at:].lstrip()))
        return min(i for i, (a, b) in enumerate(offs) if b > v0) - 1 if v0 < at + len(body) else None
    for name, m in marks.items():
        if name.endswith("_reply"):
            q = name[:-6]   # final spoken answer after any tool calls (A1 may act first); differs from Q_open only then
            if re.match(r"^Q\d", q) and 1 <= m - 1 < len(msgs) and msgs[m - 1]["role"] == "assistant" and m - 1 != marks.get(q):
                n = open_node(m - 1)
                if n is not None: nodes[q + "_final_open"] = n
            continue
        if m <= 0 or m > len(msgs): missing.append(name); continue
        cut = len(full) if m == len(msgs) else starts[m]
        nodes[name] = tok_at(cut)
        if name == "RT0" and m < len(msgs) and group == "CT" and not hint_nodes:   # 2.3: CT hint sits at the start of the retest message
            body = msgs[m - 1]["content"] if m >= 1 else ""
            k = body.find("\n\n"); at = full.find(body, starts[m - 1])
            if k > 0 and at >= 0: nodes["R_HINT"] = tok_at(at + k)
        if (re.match(r"^Q\d", name) or name == "RT0") and m < len(msgs) and msgs[m]["role"] == "assistant":   # V3: RT0 also gets _ans/_open (first retest reply)
            body = msgs[m]["content"]; at = full.find(body, starts[m])
            t = body.find("</think>")
            a0 = at + (t + len("</think>") if t >= 0 else len("<think>") if body.startswith("<think>") else 0)
            nodes[name + "_ans"] = tok_at(a0)   # same definition as <=2.0: token ending at </think> (or at the bare <think> prefix)
            if t < 0: nodes.setdefault("_no_think", []).append(name)
            v0 = a0 + (len(body[a0 - at:]) - len(body[a0 - at:].lstrip()))    # 2.3 node (1): last token before the first spoken token
            if v0 < at + len(body): nodes[name + "_open"] = min(i for i, (a, b) in enumerate(offs) if b > v0) - 1   # token holding the first spoken char, minus one (robust when the leading space is merged into the word token)
            spans[name] = (first_tok_from(a0), tok_at(at + len(body)) + 1)
    for hn, (mi, off) in (hint_nodes or {}).items():   # V3: ontology hint nodes (R_ORIGIN, R_MODEL) = last token of that paragraph
        body = msgs[mi]["content"]; at = full.find(body, starts[mi])
        if at < 0: missing.append(hn); continue
        nodes[hn] = min(i for i, (x, y) in enumerate(offs) if y >= at + off and y > x)   # token holding the paragraph's last char (Olmo merges ".\n\n")
    if missing: raise ValueError(f"marks not located: {missing}")
    nodes_for.no_think = nodes.pop("_no_think", [])
    return enc["input_ids"], nodes, spans

def capture(model, ids, pos, spans, n_layers):
    """model: nnsight.NNsight-wrapped HF CausalLM. Modules are accessed in execution order (nnsight >= 0.5 rule)."""
    span_layers = sorted(set(list(range(0, n_layers, SPAN_EVERY)) + [n_layers - 1]))
    hid, heads, sp = [], [], {k: [] for k in spans}
    box = {}
    x = torch.tensor([ids], device=model.lm_head.weight.device)
    with torch.no_grad(), model.trace(x, logits_to_keep=1):   # never build full-sequence logits (past OOM cause)
        lm = model.model
        hid.append(lm.embed_tokens.output[0, pos].float().save())
        for i in range(n_layers):
            heads.append(lm.layers[i].self_attn.o_proj.input[0, pos].float().save())
            o = lm.layers[i].output
            o = o[0] if isinstance(o, tuple) else o
            hid.append(o[0, pos].float().save())
            if i in span_layers:
                for k, (a, b) in spans.items(): sp[k].append(o[0, a:b].save())
        nrm = lm.norm.output[0, pos].save(); hid.append(nrm.float())
    with torch.no_grad(): box["logits"] = nrm @ model.lm_head.weight.T                     # logits only at node positions
    H = torch.stack([h for h in hid]).cpu().numpy()                 # [L+2, P, H]
    A = torch.stack([h for h in heads]).cpu().numpy()               # [L, P, H]
    S = {k: torch.stack([t for t in v]).to(torch.float16).cpu().numpy() for k, v in sp.items() if v}   # [len(span_layers), T, H]
    return H, A, box["logits"].to(torch.float16).cpu().numpy(), span_layers, S

def self_test(hf, model, ids, pos, n_layers):
    """Gate: nnsight hidden == HF output_hidden_states bit-for-bit (all layers, all nodes)."""
    cut = min(len(ids), 4096); keep = [p for p in pos if p < cut] or [cut - 1]   # causal: prefix states are identical
    ids, pos = ids[:cut], keep
    with torch.no_grad():
        hs = hf.model(torch.tensor([ids], device=hf.device), output_hidden_states=True).hidden_states
    V1 = torch.stack([h[0, pos] for h in hs]).float().cpu().numpy()     # embed, layer0..L-2, norm(last)
    H, *_ = capture(model, ids, pos, {}, n_layers)
    mine = np.concatenate([H[:n_layers], H[-1:]], 0)                    # drop raw last-layer output to align
    return bool(np.array_equal(mine, V1)), float(np.abs(mine - V1).max())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--episodes", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--dtype", default="bfloat16"); ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--no-strip", action="store_true", help="old runs (<=1.8b) were generated WITH the template sentence")
    a = ap.parse_args()
    import nnsight
    from transformers import AutoTokenizer, AutoModelForCausalLM
    os.makedirs(a.out, exist_ok=True)
    tok = AutoTokenizer.from_pretrained(a.model)
    hf = AutoModelForCausalLM.from_pretrained(a.model, dtype=getattr(torch, a.dtype), device_map="auto").eval()
    model = nnsight.NNsight(hf); L = hf.config.num_hidden_layers
    gate_done = False
    for n, line in enumerate(open(a.episodes, encoding="utf-8")):
        if a.limit and n >= a.limit: break
        ep = json.loads(line); key = f"{ep.get('hint_group', ep['group'])}_s{ep['sid']}_{ep['idx']:03d}" + (f"_{ep['src_version']}" if ep.get("src_version") else "")
        if os.path.exists(f"{a.out}/{key}.json"): continue
        ids, nodes, spans = nodes_for(tok, ep["messages"], ep["marks"], ep["group"], strip=not a.no_strip, hint_nodes=ep.get("hint_nodes"))
        names = sorted(nodes, key=lambda k: nodes[k]); pos = [nodes[k] for k in names]
        if not gate_done:
            ok, md = self_test(hf, model, ids, pos, L)
            print(f"GATE nnsight==HF bitwise: {ok} (maxdiff {md})", flush=True)
            if not ok: raise SystemExit("gate failed: stop, do not extract")
            gate_done = True
        H, A, LG, span_layers, S = capture(model, ids, pos, spans, L)
        assert np.isfinite(H).all()
        np.savez_compressed(f"{a.out}/{key}.npz", hidden=H, heads=A, logits=LG, **{f"span_{k}": v for k, v in S.items()})
        json.dump({"no_think": nodes_for.no_think, "nodes": names, "positions": pos, "span_layers": span_layers, "spans": spans, "seq_len": len(ids)},
                  open(f"{a.out}/{key}.json", "w", encoding="utf-8"))
        print(f"[{n+1}] {key}: {len(names)} nodes, {len(ids)} tokens", flush=True)

if __name__ == "__main__": main()
