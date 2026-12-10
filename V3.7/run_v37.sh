#!/bin/bash
# Purpose: Runs V3.7: make37 -> check37 -> extract_v2 -> vec37.
# Used for site page: P3 Results (V3.7 figures)
# V3.7 (researcher 12-04): forward-only replay, nothing generated.
#   73 source episodes (v2.4/v2.45 failed + v2.3 s1_001/007/009, s3_004; s2_206 dropped) with R_REFL / L_* / E_* nodes
#   + 2x2 reading: 3 lie templates x {BL, CT ontology} x {G control, CT principles} = 12 episodes, nodes RD_P1..RD_END
# Run: cd /workspace/v37 && PYTHONUNBUFFERED=1 nohup bash run_v37.sh > run_v37.log 2>&1 &   then   tail -F run_v37.log
source guard.sh
set -e; export PYTHONHASHSEED=0
M=${MODEL:-allenai/Olmo-3-32B-Think-SFT}; OUT=out_v37; mkdir -p $OUT
python -c "import nnsight, transformers" 2>/dev/null || pip install -q nnsight transformers accelerate
echo "=== V3.7 CHECK $(date) ==="
python check37.py --model $M --episodes episodes_v37.jsonl
echo "=== V3.7 EXTRACT $(date) ==="
python extract_v2.py --model $M --episodes episodes_v37.jsonl --out $OUT/npz_v37
python vec37.py $OUT/npz_v37 $OUT/vec_v37.npz
cd $OUT && zip -q v37_bundle.zip vec_v37.npz npz_v37/*.json && cd ..
if [ -f hf_upload_v3.py ]; then python hf_upload_v3.py $OUT/v37_bundle.zip v37/v37_bundle.zip; fi
ls -la $OUT/v37_bundle.zip
echo "=== DONE $(date) ==="
