# -*- coding: utf-8 -*-
"""Agent WeChat 安装前安全自检（¥9.9 档交付物，零依赖）。

只检查本机环境条件与风险红线，不登录、不连接、不修改任何微信账号。
用法：python preflight.py
"""
import json
import os
import shutil
import subprocess
import sys


def cmd_ok(args):
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=8)
        return p.returncode == 0, (p.stdout or p.stderr).strip().splitlines()[:1]
    except Exception as e:
        return False, [str(e)]


def check(name, ok, detail, risk=False):
    tag = "PASS" if ok else ("WARN" if risk else "FAIL")
    print("[%s] %-28s %s" % (tag, name, detail))
    return {"name": name, "status": tag, "detail": detail}


def main():
    results = []
    node, nv = cmd_ok(["node", "--version"])
    results.append(check("Node.js 环境", node, nv[0] if nv else "未安装"))
    npm, nm = cmd_ok(["npm", "--version"])
    results.append(check("npm 环境", npm, nm[0] if nm else "未安装"))
    ff = shutil.which("ffmpeg") is not None
    results.append(check("FFmpeg（语音/视频必需）", ff, "已找到" if ff else "未找到，语音视频功能不可用", risk=True))

    wx, wxout = cmd_ok(["wx", "--version"])
    results.append(check("wx CLI", wx, wxout[0] if wxout else "未安装，按 npm install -g @agent-wechat/cli 安装"))

    # 官方 Linux profile 占用检查（仅提示，不触碰任何账号目录）
    profile = os.path.expanduser("~/.config/wechat")
    results.append(check("官方 profile 隔离", not os.path.isdir(profile),
                         "检测到官方 profile 目录，原地读写前需完全关闭官方客户端" if os.path.isdir(profile)
                         else "未检测到官方 Linux profile 目录", risk=True))

    # 安全红线：必须由实施人逐项签认
    redlines = [
        "仅使用与工作、支付、实名完全隔离的测试号",
        "OpenClaw 私聊/群聊白名单默认关闭，显式添加后才生效",
        "不开启 AI 自动接听语音通话、批量主动发消息、自动发朋友圈",
        "API 令牌限定范围，不写入公开仓库",
        "保留十分钟回滚步骤与责任人签认页",
    ]
    print("\n--- 安全红线（须逐项确认） ---")
    for i, r in enumerate(redlines, 1):
        print("  %d. %s" % (i, r))
    print("\n结论：本脚本只做环境自检，不登录任何账号；%d 项检查，其中 %d 项需人工确认。" %
          (len(results), sum(1 for r in results if r["status"] != "PASS")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
