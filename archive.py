# -*- coding: utf-8 -*-
"""Agent WeChat 群消息离线归档与摘要工具（零依赖，虚构样例可跑通）。

用法：
    python archive.py sample.jsonl result.csv
    python archive.py --self-test

输入 JSONL 每行字段：chat, sender, time, text
输出 CSV 固定列：chat, time, sender, category, order_id, amount, action, summary, need_human
"""
import csv
import json
import re
import sys

ORDER_RE = re.compile(r"(?:订单号|单号|order[_\s-]?id)\s*[:：#]?\s*([A-Za-z0-9-]{4,24})", re.I)
AMOUNT_RE = re.compile(r"(?:¥|￥|金额\s*[:：]?\s*)(\d+(?:\.\d{1,2})?)")
TODO_RE = re.compile(r"(?:麻烦|请|需要|待|帮忙|催|确认|核对|发货|退款|改价)")
RISK_RE = re.compile(r"(?:投诉|升级|赔付|退款|封号|事故|超时|报错)")


def classify(text):
    if RISK_RE.search(text):
        return "RISK"
    if ORDER_RE.search(text) or AMOUNT_RE.search(text):
        return "ORDER"
    if TODO_RE.search(text):
        return "TODO"
    return "INFO"


def row_of(rec):
    text = str(rec.get("text", "")).strip()
    cat = classify(text)
    order = ORDER_RE.search(text)
    amount = AMOUNT_RE.search(text)
    return {
        "chat": str(rec.get("chat", "")),
        "time": str(rec.get("time", "")),
        "sender": str(rec.get("sender", "")),
        "category": cat,
        "order_id": order.group(1) if order else "",
        "amount": amount.group(1) if amount else "",
        "action": "转人工复核" if cat == "RISK" else ("记入待办" if cat in ("ORDER", "TODO") else "仅归档"),
        "summary": text[:60].replace("\n", " "),
        "need_human": "YES" if cat == "RISK" else "NO",
    }


def run(src, dst):
    rows = []
    with open(src, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(row_of(json.loads(line)))
    fields = ["chat", "time", "sender", "category", "order_id", "amount", "action", "summary", "need_human"]
    with open(dst, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    risk = sum(1 for r in rows if r["category"] == "RISK")
    orders = sum(1 for r in rows if r["category"] == "ORDER")
    print("ROWS=%d ORDER=%d RISK=%d OUT=%s" % (len(rows), orders, risk, dst))
    return rows


def self_test():
    import os
    base = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(base, "sample.jsonl")
    dst = os.path.join(base, "_selftest_result.csv")
    rows = run(src, dst)
    assert len(rows) == 6, "rows should be 6"
    assert sum(1 for r in rows if r["category"] == "RISK") == 1, "one risk row"
    assert sum(1 for r in rows if r["order_id"]) == 2, "two order rows"
    assert rows[0]["order_id"] == "A1024", "first order id"
    assert [r["need_human"] for r in rows].count("YES") == 1
    print("SELF-TEST PASS 6/6")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--self-test":
        self_test()
    elif len(sys.argv) >= 3:
        run(sys.argv[1], sys.argv[2])
    else:
        print("usage: python archive.py <input.jsonl> <output.csv> | --self-test")
