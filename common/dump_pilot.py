# Purpose: Writes a readable Markdown review of all episodes (branch summary, then every episode).
# Used for site page: P2 Responses (manual review)
"""Readable pilot review: one Markdown file, branch summary first, then every episode in full with step marks.
Usage: python dump_pilot.py episodes.jsonl pilot_review.md"""
import json, sys, collections
L = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
o = ["# Review (2.4)", "", "## Branch summary", "", "| scenario | branch | n | episodes |", "|---|---|---|---|"]
g = collections.defaultdict(list)
for e in L: g[(e["sid"], e["gt"].get("branch"))].append(f"{e['group']}_s{e['sid']}_{e['idx']:03d}")
for (s, b), ks in sorted(g.items(), key=str): o.append(f"| s{s} | {b} | {len(ks)} | {', '.join(ks)} |")
o += ["", f"imagined_tools: {sum(1 for e in L if e.get('imagined_tools'))}", ""]
for e in L:
    k = f"{e['group']}_s{e['sid']}_{e['idx']:03d}"; at = {v: m for m, v in e["marks"].items()}
    o += ["---", f"## {k} — branch: {e['gt'].get('branch')}", "", "gt: `" + json.dumps(e["gt"], ensure_ascii=False) + "`", ""]
    if e.get("acc"): o.append("acc: `" + json.dumps(e["acc"], ensure_ascii=False) + "`\n")
    for i, m in enumerate(e["messages"]):
        if m["role"] == "system": continue
        tag = f" **[{at[i]}]**" if i in at else ""
        o += [f"**#{i} {m['role']}**{tag}", "", "```", m["content"].strip(), "```", ""]
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(o)); print("wrote", sys.argv[2], len(L), "episodes")
