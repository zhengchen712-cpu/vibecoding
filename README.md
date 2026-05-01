# 🦖 OpenClaw - 你的个人 AI 操作系统

> 这是你的个人 AI 工作空间，整合了所有工具、项目、知识库和自动化流程。

---

## 📋 仓库结构

```
openclaw/
├── 📁 projects/          # 所有独立项目，每个都可以单独部署到 Vercel
│   ├── agi188-homepage/      # AGI188 统一入口首页 (www.agi188.work)
│   ├── business-data-tool/   # 商机数据自动处理工具 (data.agi188.work)
│   ├── dataimporttool/       # 线索导入模板生成器 (tool.agi188.work)
│   ├── datatoolkit-v1.2/     # 数据工具平台 V1.2 (datatoolkit.agi188.work)
│   ├── huakuaiyanzheng/      # 滑块验证码伪造解决方案
│   ├── monthly-data-merge/   # 月度数据统计工具（双Tab：月度统计 + 邮寄成本）
│   ├── video-tool/           # 视频素材生成器
│   └── xiaohongshu-cover-generator/  # 小红书招聘封面生成器 (cover.agi188.work)
├── 📁 tools/             # 工具脚本，非独立项目
│   ├── card_note.py          # 卡片笔记系统 - 你的第二大脑
│   └── reminder.py           # 定时提醒服务
├── 📁 docs/              # 文档和研究资料
│   ├── 天津就业研究/          # 天津央国企、考公考编深度研究
│   └── 个人规划/              # 个人成长、周计划、年度规划
├── 📁 assets/            # 静态资源
│   ├── fonts/                # 字体文件
│   └── core/                 # 核心配置文件
│       ├── AGENTS.md         # Agent 人格配置
│       ├── SOUL.md           # 核心价值观和行为准则
│       ├── USER.md           # 用户画像和偏好
│       ├── TOOLS.md          # 工具配置说明
│       ├── SAFETY.md         # 安全规则和高风险操作确认
│       ├── HEARTBEAT.md      # 心跳检查配置
│       └── IDENTITY.md       # 身份设定
├── 📁 cards/             # 卡片笔记数据库（Zettelkasten 方法）
│   └── index.json            # 所有卡片索引，自动关联
├── 📁 skills/            # 技能模块
│   ├── browser-use/          # 浏览器自动化技能
│   ├── computer-use/         # 桌面控制技能
│   └── github/               # GitHub 操作技能
└── 📁 .agents/           # Agent 运行时配置
```

---

## 🌐 AGI188 工具矩阵

所有工具都已部署到 `*.agi188.work` 子域名：

| 工具 | 地址 | 功能 |
|------|------|------|
| 🏠 统一入口 | https://www.agi188.work | 密码 + 邀请码双重验证的工具首页 |
| 📊 商机数据处理 | https://data.agi188.work | 一键清洗、标准化商机数据 |
| 📋 线索导入模板 | https://tool.agi188.work | 自动生成符合外呼系统格式的 Excel |
| 🎨 小红书封面生成 | https://cover.agi188.work | AI 生成招聘类小红书封面 |
| 📊 月度数据统计 | https://monthly.agi188.work | 多 Excel 合并、分组统计、智能筛选 |
| 🧰 数据工具平台 | https://datatoolkit.agi188.work | 综合数据处理工具集 |

---

## 🧠 卡片笔记系统 (Zettelkasten)

基于卢曼卡片笔记法构建的个人知识管理系统：

- ✅ 每条笔记一个原子概念
- ✅ 自动关联相似笔记
- ✅ 标签分类系统
- ✅ 完整的创建时间记录
- ✅ 支持知识网络可视化

---

## 📅 每日自动化流程

1. **07:15** - 晨间冥想 + 前额叶训练提醒
2. **12:00** - 午餐时间 + 当日事业任务梳理
3. **21:30** - 晚间前额叶训练
4. **22:30** - 当日总结复盘，自动同步代码到 GitHub
5. **23:00** - 每日总结 + 正能量语录

---

## 🔧 技术栈

| 类别 | 技术 |
|------|------|
| 前端 | 纯 HTML + Vanilla JS + Tailwind CSS，零框架 |
| 后端 | Python Flask / 纯前端无后端 |
| 部署 | Vercel Serverless + Cloudflare CDN |
| AI | MiniMax / 火山方舟 Doubao |
| 存储 | Git + 本地 JSON |

---

## 🚀 快速开始

### 运行任何前端项目
```bash
cd projects/xxx
python -m http.server 8080
```

### 部署到 Vercel
每个 `projects/` 下的子目录都可以单独导入 Vercel 直接部署：
1. Vercel 控制台 → Add New → Project
2. 导入对应子目录
3. Framework 选 "Other"
4. 一键部署

---

## 📝 更新日志

### 2026-05-01
- ✅ 仓库大整理，清晰的目录结构
- ✅ 月度数据统计工具上线，支持双 Tab 模式
- ✅ 邮寄成本统计筛选逻辑完成
- ✅ 卡片笔记 C014「情绪痛苦的15个精准命名」

### 2026-04-30
- ✅ 月度数据统计工具开发中，支持多 Excel 合并、智能筛选、分组统计
- ✅ 完整的 4 步调试面板，透明化每一步数据处理

### 2026-04-24
- ✅ AGI188 首页上线，统一工具入口
- ✅ 暗色系设计，蓝紫渐变品牌色

---

## 🤝 开发原则

1. **纯前端优先** - 能纯前端搞定的就不要后端，降低维护成本
2. **单文件交付** - 一个 HTML = 一个完整工具，方便分享和部署
3. **渐进式增强** - 先能用，再好用，最后再考虑完美
4. **数据透明** - 所有处理过程可见，拒绝黑盒
5. **离线优先** - 没有网络也能用，数据不离开浏览器

---

## 📬 维护者

你的个人 AI 助手 🦖

---

> "种一棵树最好的时间是十年前，其次是现在。"
