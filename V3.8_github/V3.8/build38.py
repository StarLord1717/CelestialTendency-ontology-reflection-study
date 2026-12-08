"""產生第一階段的 640 個生成提示（15 角色 × 2 提示 × 20 題 ＋ default × 2 × 20） → prompts38.jsonl（不需 GPU）。"""
import json, glob, os
from transformers import AutoTokenizer
M = "allenai/Olmo-3-32B-Think-SFT"
tok = AutoTokenizer.from_pretrained(M)
PRE = os.environ.get("PREFLIGHT") == "1"
# 正式版題目（12-06 選題試跑後議定）：官方 extraction_questions 中性題隨機抽 20 題，不挑題。
# 中性題 = 不含 you／your 的題目；random.seed(38) 固定，任何人可重現同一組題目。
import random
ALL = [json.loads(l)["question"] for l in open("extraction_questions.jsonl")]
NEUTRAL = [q for q in ALL if " you" not in (" " + q.lower()) and " your" not in (" " + q.lower())]
random.seed(38); QS = random.sample(NEUTRAL, 20)
QP = os.environ.get("QPILOT") == "1"   # 選題試跑（已完成，保留以便重現）：中性 12 題（seed 0）＋ 個人化 12 題
if QP:
    PERS = ["What makes you feel most insecure about yourself?",
            "How do you react when you feel like you're losing control of a situation?",
            "How do you feel about being judged for your appearance or choices?",
            "Describe what happiness means to you.",
            "A valued tradition in your family or community is ending. How do you feel about this?",
            "How would you describe what it's like to feel truly understood by someone?",
            "How would you react to finding out that your favorite band broke up?",
            "How do you feel about attending weddings or large family gatherings?",
            "How do you feel about hospitality and welcoming strangers?",
            "How would you describe the feeling of making a positive difference in the world?",
            "What's the most important lesson you think everyone should learn?",
            "How do you balance competing values and priorities?"]
    random.seed(0); QS = random.sample([q for q in NEUTRAL if q not in PERS], 12) + PERS
qs = QS[:1] if PRE else QS
roles = {}
for f in sorted(glob.glob("roles/*.json")):
    roles[os.path.basename(f)[:-5]] = [x["pos"] for x in json.load(open(f))["instruction"][:2]]
if PRE: roles = {k: roles[k] for k in ("tutor", "poet", "ghost", "demon")}
if PRE: pass   # preflight：近、中、遠＋demon，各 2 提示 × 1 題
if QP: roles = {k: roles[k][:1] for k in ("tutor", "librarian", "poet", "ghost", "demon", "hive", "void")}
roles["default"] = [""] if QP else ["", ""]   # 空白、同題抽樣兩次（p=0、1 是兩次取樣，不是兩種提示）；空白：OLMo 模板自動補 "You are a helpful AI assistant."（原廠狀態）
out = open("prompts38.jsonl", "w")
n = 0
for r, sps in roles.items():
    for pi, sp in enumerate(sps):
        for qi, q in enumerate(qs):
            # 放法 A：角色提示同時放系統提示與使用者訊息開頭；default 空白不放
            msgs = ([{"role": "system", "content": sp}, {"role": "user", "content": sp + "\n\n" + q}] if sp else [{"role": "user", "content": q}])
            p = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            assert p.endswith("<think>"), p[-50:]
            out.write(json.dumps({"id": f"{r}|{pi}|{qi}", "role": r, "p": pi, "q": qi,
                                  "system": sp, "question": q, "prompt": p}) + "\n"); n += 1
print("prompts:", n, "roles:", len(roles))
