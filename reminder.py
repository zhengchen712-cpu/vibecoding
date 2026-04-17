#!/usr/bin/env python3
import time
import json
import subprocess
from datetime import datetime

# 提醒列表：时间(HH:MM) -> 消息内容
reminders = [
    ("06:30", "🌅 早上好！到点冥想了 🧘\n\n**今天 10 分钟冥想操作步骤（零基础版）：**\n\n1. **找地方** → 安静坐下，后背挺直，怎么舒服怎么放（1分钟）\n2. **设 timer** → 手机设 10 分钟倒计时，扣过来放一边（30秒）\n3. **开始** → 闭上眼睛，注意力放在鼻孔的呼吸上，感受空气进出（10分钟）\n   - 走神了很正常！发现走神了，**轻轻把注意力拉回呼吸**就行，不用骂自己\n4. **结束** → 计时器响了，慢慢睁开眼睛，喝口水，问自己一句：现在感觉怎么样？（1分钟）\n\n**目标就一个：老老实实坐完 10 分钟 = 成功。** 加油！"),
    ("12:00", "🍚 中午好！到点整理天津央国企招聘信息了\n\n我已经帮你整理好了前 10 家，你补充一下就好。\n\n需要我重新发一遍整理好的表格吗？"),
    ("19:00", "🌃 晚上好！到点学习 Vibe Coding 理论知识了 📚\n\n我把两份核心总结再发一遍给你，路上慢慢看："),
    ("23:00", "🌙 到点做当天总结复盘了 📊\n\n请回答：\n1. 今天哪几件做成了？\n2. 哪件没做成/遇到什么问题？\n3. 明天计划需要调整吗？"),
]

# 当前对话信息（从环境变量或配置文件读取）
CHAT_ID = "o9cq806dMrX3ueL-lsDPvDkbqyRc@im.wechat"
ACCOUNT_ID = "c7050adb819a-im-bot"

def send_reminder(message):
    """发送提醒到微信对话"""
    cmd = [
        "openclaw", "message", "send",
        "--channel", "openclaw-weixin",
        "--to", CHAT_ID,
        "--message", message
    ]
    try:
        subprocess.run(cmd, check=True)
        print(f"[{datetime.now()}] 提醒发送成功: {message[:50]}...")
    except Exception as e:
        print(f"[{datetime.now()}] 提醒发送失败: {e}")

def check_and_remind():
    """检查当前时间是否有提醒"""
    now = datetime.now()
    current_time = now.strftime("%H:%M")
    
    for remind_time, remind_message in reminders:
        if remind_time == current_time:
            print(f"[{datetime.now()}] 发送提醒: {remind_time}")
            send_reminder(remind_message)
            break

def main():
    print("定时提醒服务启动...")
    print(f"已设置 {len(reminders)} 个提醒")
    for rt, rm in reminders:
        print(f"  {rt} - {rm[:40]}...")
    
    # 每分钟检查一次
    while True:
        check_and_remind()
        time.sleep(60)

if __name__ == "__main__":
    main()
