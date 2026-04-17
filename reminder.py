#!/usr/bin/env python3
import time
import json
import subprocess
from datetime import datetime

# 日程表：日期 -> [(时间HH:MM, 消息内容), ...]
# 格式：YYYY-MM-DD
schedule = {
    "2026-04-17": [
        ("06:30", "🌅 早上好！到点冥想了 🧘\n\n**今天 10 分钟冥想操作步骤（零基础版）：**\n\n1. **找地方** → 安静坐下，后背挺直，怎么舒服怎么放（1分钟）\n2. **设 timer** → 手机设 10 分钟倒计时，扣过来放一边（30秒）\n3. **开始** → 闭上眼睛，注意力放在鼻孔的呼吸上，感受空气进出（10分钟）\n   - 走神了很正常！发现走神了，**轻轻把注意力拉回呼吸**就行，不用骂自己\n4. **结束** → 计时器响了，慢慢睁开眼睛，喝口水，问自己一句：现在感觉怎么样？（1分钟）\n\n**目标就一个：老老实实坐完 10 分钟 = 成功。** 加油！"),
        ("12:00", "🍚 中午好！到点整理前 10 家天津央国企招聘信息到表格\n\n我已经帮你整理好了内容，你直接复制粘贴补充就行。"),
        ("19:00", "🌃 晚上好！到点学习 Vibe Coding 理论知识了 📚\n\n我把两份核心总结发给你，慢慢看：\n\n---\n\n# 💻 Vibe Coding 核心理论\n\n## 1. 什么是 Vibe Coding？\n**你负责想法和方向，AI 负责写代码和调错，你们一起共振出产品**。\n\n- 你 = 产品经理 + 架构师 + 测试\n- AI = 高级程序员\n- 不用每一行都自己写，你管\"做什么\"，AI 管\"怎么做\"\n\n## 2. 标准工作流\n```\n你提需求 → AI写代码 → 你审查测试 → 通过/打回 → 重复\n```\n\n- **提需求**：说清楚\"做什么\"和\"为什么\"，不用说太细\n- **审查**：不用逐行看懂，看整体逻辑，跑一下试试\n- **反馈**：对了就过，不对就告诉 AI 哪儿要改\n\n## 3. 高手心法\n✅ **小步快跑** —— 一次一个小功能，做完再下一个  \n❌ 不要一开始就要\"做一个完整网站\"\n\n✅ **你是老板** —— 不满意就让它重写，你说了算\n\n✅ **不懂就问** —— \"这段代码干嘛的？给我讲一讲\"，趁机学习\n\n✅ **错了就改** —— 把错误信息发给 AI，它通常能修好\n\n---\n\n# 📚 Claude Code Skills 核心总结（来自微信文章）\n\n## 什么是 Skill？\n给 Claude Code 装\"外挂\"的文件夹，可以放脚本、图片、数据，让 AI 自己会用。\n\n## 9 大类型\n1. **工具说明书** —— 教 AI 怎么用你们公司的库/命令\n2. **产品验收员** —— 教 AI 怎么测试代码\n3. **数据侦探** —— 教 AI 怎么查数据\n4. **流程自动化** —— 把重复工作打包成一键完成\n5. **代码脚手架** —— 生成项目模板\n6. **代码质检员** —— 规范代码质量\n7. **发布管家** —— 自动处理 PR、部署\n8. **应急手册** —— 根据错误自动排查\n9. **运维工具箱** —— 日常运维操作\n\n## 制作小贴士\n1. **别教废话** —— 只教你们公司的独特规则\n2. **一定要有避坑专区** —— 记下 AI 常踩的坑\n3. **善用文件夹** —— 细节放 references，模板放 assets，例子放 examples\n4. **别管太死** —— 给 AI 留点自由发挥空间\n5. **描述写给 AI 看** —— 是触发条件说明，不是给人看的简介\n6. **现成代码片段准备好** —— AI 专注组合，不用重复写基础代码"),
        ("23:00", "🌙 到点做当天总结复盘了 📊\n\n请回答：\n1. 今天哪几件做成了？\n2. 哪件没做成/遇到什么问题？\n3. 明天计划需要调整吗？"),
    ],
    "2026-04-18": [
        ("06:30", "🌅 早上好！到点冥想了 🧘\n\n**10 分钟呼吸冥想：**\n1. 安静坐好，设 10 分钟倒计时\n2. 注意力放在鼻孔呼吸，走神了就轻轻拉回来\n3. 完成 = 成功，加油！\n\n今天计划：\n- 上午：vibe coding 实操（搜索工具起步）\n- 下午：陪家人\n- 傍晚：散步\n- 晚上：复盘"),
        ("23:00", "🌙 到点做当天总结复盘了 📊\n\n请回答：\n1. 今天哪几件做成了？\n2. 哪件没做成/遇到什么问题？\n3. 明天计划需要调整吗？"),
    ],
}

# 当前对话信息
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
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"[{datetime.now()}] 提醒发送成功: {message[:50]}...")
        return True
    except Exception as e:
        print(f"[{datetime.now()}] 提醒发送失败: {e}")
        print(f"stdout: {result.stdout if 'result' in locals() else ''}")
        print(f"stderr: {result.stderr if 'result' in locals() else ''}")
        return False

def check_and_remind():
    """检查当前时间是否有提醒"""
    now = datetime.now()
    today = now.strftime("%Y-%m-%d")
    current_time = now.strftime("%H:%M")
    
    # 检查今天有没有日程
    if today not in schedule:
        return
    
    # 检查今天这个时间有没有提醒
    for remind_time, remind_message in schedule[today]:
        if remind_time == current_time:
            print(f"[{datetime.now()}] 发送提醒: {today} {remind_time}")
            send_reminder(remind_message)
            break

def add_reminder(date, time, message):
    """添加一个提醒（可以后续调用扩展）"""
    if date not in schedule:
        schedule[date] = []
    schedule[date].append((time, message))
    # 按时间排序
    schedule[date].sort(key=lambda x: x[0])

def main():
    print("=== 定时提醒服务启动 ===")
    total = sum(len(events) for events in schedule.values())
    print(f"已加载 {len(schedule)} 天日程，共 {total} 个提醒")
    for date, events in schedule.items():
        print(f"  {date}: {len(events)} 个提醒")
    
    # 每分钟检查一次
    while True:
        check_and_remind()
        time.sleep(60)

if __name__ == "__main__":
    main()
