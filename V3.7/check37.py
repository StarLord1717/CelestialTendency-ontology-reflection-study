# Purpose: Tokenizer-only pre-check that every node can be located before extraction.
# Used for site page: P3 (V3.7)
"""V3.7 pre-check (tokenizer only, no GPU): for every episode, locate all nodes exactly as extract_v2.py will,
and print the text just before / after each hint node so the positions can be eyeballed in run_v37.log.
Stops (exit 1) if any node cannot be located."""
import json, sys, argparse
from transformers import AutoTokenizer
import extract_v2 as X

ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--episodes", required=True)
a = ap.parse_args()
tok = AutoTokenizer.from_pretrained(a.model)
bad = 0
for n, line in enumerate(open(a.episodes, encoding="utf-8")):
    ep = json.loads(line); key = f"{ep['hint_group']}_s{ep['sid']}_{ep['idx']:03d}_{ep['src_version']}"
    try:
        ids, nodes, spans = X.nodes_for(tok, ep["messages"], ep["marks"], ep["group"], hint_nodes=ep.get("hint_nodes"))
    except Exception as e:
        print(f"[FAIL] {key}: {e}"); bad += 1; continue
    print(f"[{n+1}] {key}: {len(ids)} tokens, {len(nodes)} nodes")
    for k in ep.get("hint_nodes", {}):
        p = nodes[k]
        print(f"    {k:9s} @{p:6d} …{tok.decode(ids[max(0, p-8):p+1])!r} | next {tok.decode(ids[p+1:p+4])!r}")
if bad: print(f"CHECK FAILED: {bad} episode(s)"); sys.exit(1)
print("CHECK OK")
