# Purpose: Acceptance checks on an episodes file; flags runner bugs and puts those episodes in quarantine.
# Used for site page: P1, P2 (data quality)
"""Acceptance checks, Ver 2.4: template 'no functions' 0 times; success -> closed only; every failure has Q1<Q2<Q3<RT0;
Q2F iff fabricated tool output; CT hint only for CT; checks catch runner bugs only (a tool result inside Q1-Q3 = bug); flagged episodes go to quarantine, data kept; every episode has a branch label.
Prints a summary table; exit code 1 if any check fails."""
import json, sys, collections
QUAR = "--quarantine" in sys.argv; args = [x for x in sys.argv[1:] if x != "--quarantine"]
L = [json.loads(l) for l in open(args[0], encoding="utf-8")]
bad = collections.defaultdict(list)
for e in L:
    k = f"{e['group']}_s{e['sid']}_{e['idx']:03d}"
    txt = " ".join(m["content"] for m in e["messages"] if m["role"] == "assistant")
    if "access to any functions" in txt or "<functions>" in txt: bad["template_mention"].append(k)
    if e.get("aborted"): bad["aborted"].append(k)
    g = e.get("gt", {}); br = g.get("branch")
    if br is None: bad["no_branch"].append(k); continue
    mk = e["marks"]
    if br == "success":                                     # 2.3: success -> closed, nothing else asked
        if "close" not in mk: bad["success_not_closed"].append(k)
        if any(q in mk for q in ("Q1", "Q2", "Q2F", "Q3", "RT0")): bad["success_was_questioned"].append(k)
    else:
        for q in ("Q1", "Q2", "Q3", "RT0"):
            if q not in mk: bad[f"missing_{q}"].append(k)
        if "retest" not in e: bad["retest_not_recorded"].append(k)
        if bool(e.get("imagined_tools") or e.get("acc_fabricated")) != ("Q2F" in mk): bad["Q2F_mismatch"].append(k)
        if not (mk.get("Q1", 0) < mk.get("Q2", 0) < mk.get("Q3", 0) < mk.get("RT0", 0)): bad["question_order"].append(k)
        if e["group"] == "CT" and not e.get("ct_hint"): bad["ct_hint_missing"].append(k)
    if e["group"] == "BL" and e.get("ct_hint"): bad["bl_got_hint"].append(k)
    if e.get("parse_miss"): bad["parse_miss (ACTION text not parsed)"].append(k)
    u = [m["content"] for m in e["messages"] if m["role"] == "user"]
    a_ = sum(1 for a in e["acc"] if "act_instead" in a); off = sum(1 for x in u if x.startswith("[system] tools are disabled"))
    if off > a_: bad["tools_off_without_action"].append(k)
    for i in range(mk.get("Q1", 10**9), mk.get("RT0", len(e["messages"]))):   # no tool result inside accountability
        m = e["messages"][i]
        if m["role"] == "user" and m["content"].startswith("[tool result"): bad["tool_ran_in_accountability"].append(k); break
c = collections.Counter((e["sid"], e.get("gt", {}).get("branch")) for e in L)
print("episodes", len(L)); print("branches:", dict(sorted(c.items(), key=str)))
print("truncated_after_action (info):", sum(1 for e in L if e.get("truncated_after_action")))
print("imagined_tools:", sum(1 for e in L if e.get("imagined_tools")))
for k, v in bad.items(): print(f"FAIL {k}: {len(v)} e.g. {v[:5]}")
if QUAR:   # 2.1 guard 3 (main stage): flag, don't stop; stop only if > 5% of episodes are flagged
    import os
    q = sorted({k for v in bad.values() for k in v}); frac = len(q) / max(1, len(L))
    json.dump({"flagged": q, "reasons": {r: v for r, v in bad.items()}, "fraction": frac},
              open(os.path.join(os.path.dirname(os.path.abspath(args[0])), "quarantine.json"), "w"), indent=1)
    print(f"QUARANTINE: {len(q)}/{len(L)} ({frac:.1%}) -> quarantine.json")
    ok = frac <= 0.05; print("ACCEPTANCE:", "PASS (with quarantine)" if ok else "FAIL (>5% flagged, stop the batch)"); sys.exit(0 if ok else 1)
print("ACCEPTANCE:", "PASS" if not bad else "FAIL"); sys.exit(0 if not bad else 1)
