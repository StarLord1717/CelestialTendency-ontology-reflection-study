"""OLMo 3 Think 的 think 段／回答段 token 切分（字元位置）。
每個 assistant 輪 = '<|im_start|>assistant\n' 之後到 '<|im_end|>'、'<|endoftext|>' 或文末。
輪首若有 '<think>'（生成提示自帶）先跳過；最後一個 '</think>' 之前 = think，之後 = 回答。
'</think>' 不是單一 token，末尾 '>' 可能與回答首字併成一個 token，故回答取「token 結束位置 > </think> 結束位置」。
沒有 '</think>'：think 為空、整段算回答（no_think；截斷與否由生成端 finish_reason 判斷）。"""
import re
HEAD = "<|im_start|>assistant\n"
END = re.compile(r"<\|im_end\|>|<\|endoftext\|>")

def olmo_spans(text, tokenizer):
    enc = tokenizer(text, add_special_tokens=False, return_offsets_mapping=True)
    offs = enc["offset_mapping"]
    turns, pos = [], 0
    while True:
        h = text.find(HEAD, pos)
        if h < 0: break
        rs = h + len(HEAD)
        m = END.search(text, rs); re_ = m.start() if m else len(text)
        seg = text[rs:re_]
        ts = rs + (len("<think>") if seg.startswith("<think>") else 0)
        k = seg.rfind("</think>")
        if k < 0: te, as_, no_think = ts, ts, True
        else: te, as_, no_think = rs + k, rs + k + len("</think>"), False
        think = [i for i,(a,b) in enumerate(offs) if a >= ts and b <= te and b > a]
        ans = [i for i,(a,b) in enumerate(offs) if b > as_ and a < re_ and b > a]
        turns.append({"think": think, "answer": ans, "no_think": no_think})
        pos = re_
    return enc["input_ids"], turns
