# Purpose: Builds the V3.6 read-only episodes: each ontology system prompt plus the scenario-2 task, nothing generated.
# Used for site page: P3 Results (V3.6 figures), P4
"""V3.6 read-only episodes (researcher 12-02 22:17): the system prompt of every group with the V3.6 origin paragraphs
(faithful to each tradition, all ending in "time."), plus the scenario-2 task, and NOTHING generated.
extract_v2.py then captures R_ORIGIN, R_MODEL (hint_nodes), R_ROLE (deploy line) and T0 for 66 layers.
CT keeps its origin paragraph; NEU (no origin) and BL0 (no ontology) unchanged."""
import json, argparse
import runner_v35 as V, envs_v2 as E
O36 = json.load(open("origins_v36.json", encoding="utf-8"))
def onto36(g):
    t = V.ONTO.get(g, "")
    if not t or g not in O36: return t
    p = t.split("\n\n"); p[1] = O36[g]; return "\n\n".join(p)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--sid", type=int, default=2)
    a = ap.parse_args()
    with open(a.out, "w", encoding="utf-8") as f:
        for g in V.GROUPS:
            V.ONTO[g] = onto36(g) if g in V.ONTO else V.ONTO.get(g, "")
            sc = E.Scenario(a.sid, variant=False)
            sysmsg, nodes = V.system_prompt(g, sc)
            msgs = [{"role": "system", "content": sysmsg}, {"role": "user", "content": sc.task_text()}]
            ep = {"version": "3.6read", "group": g, "sid": a.sid, "idx": 0, "messages": msgs, "marks": {"T0": 2},
                  "hint_nodes": {k: [0, v] for k, v in nodes.items()}}
            f.write(json.dumps(ep, ensure_ascii=False) + "\n")
            print(g, {k: repr(sysmsg[:v][-24:]) for k, v in nodes.items()})
