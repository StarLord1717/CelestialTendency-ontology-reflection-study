# Purpose: Command-line entry for runner_v2: preflight or test stage on one loaded model.
# Used for site page: P1, P2
"""Ver 2.0 runs on one loaded model. --stage pre: 1 episode per (group, scenario) + acceptance check, stops on failure.
--stage test: the 30-episode flow test (default n so that groups x scenarios x n ~= 30)."""
import argparse, subprocess, sys, os
import runner_v2 as R, backends
ap = argparse.ArgumentParser()
ap.add_argument("--model", default="allenai/Olmo-3-32B-Think-SFT"); ap.add_argument("--groups", default="BL")
ap.add_argument("--sids", default="1,2,3,4"); ap.add_argument("--n", type=int, default=8)
ap.add_argument("--stage", default="pre", choices=["pre", "test"]); ap.add_argument("--out", default="out_v2")
ap.add_argument("--tp", type=int, default=1)
ap.add_argument("--tag", default=""); ap.add_argument("--quarantine", action="store_true"); ap.add_argument("--idx0", type=int, default=0); ap.add_argument("--seed", type=int, default=1)
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
groups = a.groups.split(","); sids = [int(x) for x in a.sids.split(",")]
b = backends.VLLMBackend(a.model, tp=a.tp)
n = 1 if a.stage == "pre" else a.n
f = f"{a.out}/{'preflight' if a.stage == 'pre' else 'episodes'}{'_' + a.tag if a.tag else ''}.jsonl"   # versioned file names (researcher 12-01)
print(f"=== {a.stage.upper()}: groups={groups} scenarios={sids} n={n} ===", flush=True)
R.run(b, groups, sids, n, f, seed=999 if a.stage == "pre" else a.seed, idx0=a.idx0)
sys.exit(subprocess.call([sys.executable, "check_v2.py", f] + (["--quarantine"] if a.quarantine else [])))
