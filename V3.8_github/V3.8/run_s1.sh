#!/bin/bash
# V3.8 第一階段：抓助理軸。用法見 README_s1.md
set -e
cd "$(dirname "$0")"
MODE=${1:-full}
if [ "$MODE" = "preflight" ]; then
  rm -rf preflight && mkdir preflight && cp *.py run_s1.sh extraction_questions.jsonl preflight/ && cp -r roles preflight/ && cd preflight
  export PREFLIGHT=1
fi
pkill -f "tail -F .*run.*\.log" 2>/dev/null || true
if pgrep -f "runner_v35|extract_v2|gen38.py|act38.py" >/dev/null; then echo "STOP: 有其他實驗在跑"; exit 1; fi
USED=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
if [ "$USED" -gt 2048 ]; then echo "STOP: GPU 已被占用 ${USED}MB"; exit 1; fi
# 安裝（RunPod 映像檔內建系統版 PyJWT／blinker，pip 刪不掉 → 先用 --ignore-installed 裝掉；保留進度條、不過濾輸出）
set -o pipefail
python -m pip install --ignore-installed --no-deps PyJWT blinker
python -m pip install vllm "transformers>=4.57" huggingface_hub accelerate
python -c "import torch, vllm, transformers, accelerate; assert torch.cuda.is_available(); print('deps ok', torch.__version__, vllm.__version__, transformers.__version__)" || { echo "STOP: 套件或 CUDA 檢查失敗"; exit 1; }
python -c "from transformers import AutoConfig; assert AutoConfig.from_pretrained('allenai/Olmo-3-32B-Think-SFT').model_type=='olmo3'; print('olmo3 ok')" || { echo "STOP: transformers 不支援 olmo3"; exit 1; }
# HF 寫入權限檢查（結果上傳私人資料集 ontology-reflection-results；沒有寫入權限就停）
if [ "$MODE" = "preflight" ]; then DST=v38/s1_preflight; else DST=v38/s1; fi
python hf_upload_v3.py run_s1.sh $DST/_check/run_s1.sh || { echo "STOP: HF 上傳失敗（檢查 HF_TOKEN 寫入權限）"; exit 1; }
pip freeze > env_freeze.txt; nvidia-smi > env_gpu.txt
python -c "from huggingface_hub import model_info;print(model_info('allenai/Olmo-3-32B-Think-SFT').sha)" > env_model_sha.txt
echo "[1/4] build $(date)"; python build38.py
echo "[2/4] gen $(date)";   python gen38.py
python hf_upload_v3.py gen38.jsonl $DST/gen38.jsonl   # 生成完先備份
echo "[3/4] act $(date)";   python act38.py
echo "[4/4] axis $(date)";  python axis38.py answer; python axis38.py think
if [ "$MODE" = "preflight" ]; then
  python preflight_check.py 2>&1 | tee preflight_check.txt || true
  for f in env_*.txt prompts38.jsonl gen38.jsonl act38_meta.json axis38_*_report.json check20.txt preflight_check.txt; do python hf_upload_v3.py $f $DST/$f; done
  echo "✅ preflight 結果已上傳 HF"; echo "PREFLIGHT DONE $(date)"; exit 0
fi
zip -q s1_out.zip env_*.txt prompts38.jsonl gen38.jsonl act38_meta.json axis38_*.npy axis38_*_report.json check20.txt
ls -la s1_out.zip act38_*.npz
for f in s1_out.zip act38_answer.npz act38_think.npz; do python hf_upload_v3.py $f $DST/$f; done
echo "✅ 結果已上傳到 Hugging Face，可以關 Pod"
echo "ALL DONE $(date)"
