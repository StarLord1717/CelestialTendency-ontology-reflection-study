#!/bin/bash
# V3.8 選題試跑：7 角色（各 1 提示）＋ default × 24 題（官方中性 12、個人化 12）= 192 筆；生成＋抽啟動＋qsep 分析＋上傳 HF
set -e
cd "$(dirname "$0")"
pkill -f "tail -F .*run.*\.log" 2>/dev/null || true
if pgrep -f "runner_v35|extract_v2|gen38.py|act38.py|qtest.py" >/dev/null; then echo "STOP: 有其他實驗在跑"; exit 1; fi
USED=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
if [ "$USED" -gt 2048 ]; then echo "STOP: GPU 已被占用 ${USED}MB"; exit 1; fi
rm -rf qpilot && mkdir qpilot && cp *.py extraction_questions.jsonl qpilot/ && cp -r roles qpilot/ && cd qpilot
export QPILOT=1
DST=v38/s1_qpilot
echo "[1/4] build $(date)"; python build38.py
echo "[2/4] gen $(date)";   python gen38.py
echo "[3/4] act $(date)";   python act38.py
echo "[4/4] qsep $(date)";  python qsep.py
for f in prompts38.jsonl gen38.jsonl act38_meta.json qsep_report.json qsep_table.txt; do python ../hf_upload_v3.py $f $DST/$f; done
echo "✅ qpilot 結果已上傳 HF"; echo "QPILOT DONE $(date)"
