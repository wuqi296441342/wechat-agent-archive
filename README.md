# WeChat Agent Offline Archive Sample

Zero-dependency Python CLI that reads fictional group messages (JSONL) and exports a fixed-column CSV with order ID, amount, category, action and human-review flag.

- Only fictional sample data. Does not log in, connect to or read any real WeChat account.
- Self-test: `python archive.py --self-test` → `SELF-TEST PASS 6/6`
- Custom run: `python archive.py sample.jsonl result.csv`
- Output columns: `chat, time, sender, category, order_id, amount, action, summary, need_human`

Designed as a verifiable sample for the ¥29.9 "OpenClaw 接入 + 群消息归档样例" service package: the buyer can run the exact command locally before paying.
