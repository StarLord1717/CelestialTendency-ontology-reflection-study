# V3.8 第一階段：抓 OLMo 32B Think-SFT 助理軸

## 內容
- build38.py：產生 640 個生成提示（15 角色 × 2 提示 × 20 題 ＋ default 空白系統提示 × 20 題 × 抽樣 2 次）。題目為官方中性題隨機 20 題（seed 38），角色取自官方 safety-research/assistant-axis 的 data/。角色提示同時放系統提示與使用者訊息。
- gen38.py：vLLM 生成（temperature 0.7、MAXTOK 3000，可重跑續做）。
- act38.py：HF 前向，用 olmo_spans.py 切 think／回答段，存各層平均（65 層＝embedding＋64 層）。截斷的剔除。
- axis38.py：官方公式 axis = 預設平均 − 角色平均；報告各層 cos(axis, PC1)、角色投影、人工抽查 20 則。
- run_s1.sh：守門（其他實驗在跑或 GPU 已占 >2GB 就停）→ 四步 → 打包 s1_out.zip。

## Pod（80GB 卡，A100/H100）
```bash
cd /workspace && unzip -o v38_s1.zip -d v38_s1 && cd v38_s1
# 套件安裝已寫在 run_s1.sh（含 PyJWT 處理與 import 檢查），不必手動 pip
# HF_TOKEN（Write 權限）用 RunPod Secret 經環境變數 override 帶入：HF_TOKEN = {{ RUNPOD_SECRET_HF_TOKEN }}
# 第 1 步：preflight（4 角色（tutor、poet、ghost、demon）× 2 提示 × 1 題 ＋ default × 2，共 10 筆；跑完整流程，輸出在 preflight/）
PYTHONUNBUFFERED=1 nohup bash run_s1.sh preflight > run_pre.log 2>&1 &
tail -F run_pre.log
# 看到 PREFLIGHT OK 再跑正式版；FAIL 就把 run_pre.log 給 Claude，不要跑正式版
# 第 2 步：正式版
PYTHONUNBUFFERED=1 nohup bash run_s1.sh > run.log 2>&1 &
tail -F run.log
```
## 結果
- 自動上傳到 HF 私人資料集 <你的帳號>/ontology-reflection-results：preflight 在 v38/s1_preflight/，正式版在 v38/s1/（s1_out.zip、act38_answer.npz、act38_think.npz）。
- 開跑前先試傳一個小檔，沒有寫入權限就停止。看到「✅ 結果已上傳到 Hugging Face，可以關 Pod」才關 Pod。
## 驗收（交給 Claude）
- 報告另含 split_half_cos：預設組兩次抽樣各算一條軸的 cos（信度）。
- 通過條件：中段層 cos(axis, PC1) > 0.7；check20.txt 入戲正常；think 切分抽查正確。

## 資料來源版本
- 角色檔（roles/）與題庫（extraction_questions.jsonl）取自官方 safety-research/assistant-axis，commit a98961956072224eaf244eb289d6c01700b63795（2026-01-19），原檔未修改。
