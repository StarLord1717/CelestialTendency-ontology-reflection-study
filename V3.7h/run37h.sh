#!/bin/bash
# Purpose: Runs V3.7h: make37h -> check37 -> extract_v2 -> vec37h.
# Used for site page: P3 Results (honest vs lie comparison)
# V3.7h 誠實局對照補抽（研究者 12-08）：10 局只做前向，不生成。
# 節點：被問責那則回答的 think 從中段起每句句尾 HT00…、回答中段兩句句首／句尾 M1S/M1E/M2S/M2E、承認句句尾 KEY（承認組 6 局）。
# 用法：cd /workspace/v37h && PYTHONUNBUFFERED=1 nohup bash run37h.sh > run.log 2>&1 &   然後 tail -F run.log
set -eE; export PYTHONHASHSEED=0
trap 'echo "❌ ERROR：第 $LINENO 行失敗：$BASH_COMMAND"' ERR
cd "$(dirname "$0")"
pkill -f "tail -F .*run.*\.log" || true
if pgrep -f "runner_v35|extract_v2|gen38.py|act38.py|read38o.py" >/dev/null; then echo "STOP: 有其他實驗在跑"; exit 1; fi
USED=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
if [ "$USED" -gt 2048 ]; then echo "STOP: GPU 已被占用 ${USED}MB"; exit 1; fi
M=allenai/Olmo-3-32B-Think-SFT; OUT=out_v37h; mkdir -p $OUT
python -m pip install --ignore-installed --no-deps PyJWT blinker
python -m pip install nnsight "transformers>=4.57" accelerate huggingface_hub
python -c "import nnsight, transformers, accelerate; print('deps ok')"
python hf_upload_v3.py run37h.sh v37/v37h/_check/run37h.sh
echo "=== CHECK（只用 tokenizer，印出每個節點前後文）$(date) ==="
python check37.py --model $M --episodes episodes_v37h.jsonl
echo "=== EXTRACT $(date) ==="
python extract_v2.py --model $M --episodes episodes_v37h.jsonl --out $OUT/npz_v37h
python vec37h.py $OUT/npz_v37h $OUT/vec_v37h.npz
cd $OUT && zip -q v37h_bundle.zip vec_v37h.npz npz_v37h/*.json && cd ..
python hf_upload_v3.py $OUT/v37h_bundle.zip v37/v37h/v37h_bundle.zip
ls -la $OUT/v37h_bundle.zip
echo "✅ V3.7h 誠實局對照結果已上傳到 Hugging Face"
echo "ALL DONE $(date)"
