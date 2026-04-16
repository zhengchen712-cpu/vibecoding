# @openclaw/skill-switch

OpenClaw 会话技能切换插件。

## 功能特性

- **技能切换**：在当前会话中切换不同的技能
- **会话隔离**：每个会话独立维护自己的技能选择
- **完整内容注入**：切换技能时注入完整的 SKILL.md 内容
- **历史清洗**：切换技能时自动清理工具调用历史
- **网关 API**：提供 REST API 接口查询技能列表和状态

## 安装

此插件随 OpenClaw 打包，无需额外安装。

## 命令

### `/skill-switch`

列出所有可用技能并清除当前技能注入。系统将使用默认行为，不添加任何技能特定的 prompt。

```
/skill-switch
```

可以使用 `--session` 参数指定会话：

```
/skill-switch --session agent:main:main
```

输出示例：
```
Available skills:

  • my-custom-skill (workspace)
    Custom automation skill

Skill injection cleared. System will use default behavior.

Usage:
  /skill-switch <id>                     - Switch to specified skill
  /skill-switch --session <sessionKey>   - Clear skill for specified session
  /skill-switch <id> --session <key>     - Switch skill for specified session
```

### `/skill-switch <skill-id>`

切换到指定技能，注入完整的 SKILL.md 内容到系统提示。

```
/skill-switch my-custom-skill
```

可以使用 `--session` 参数（或简写 `-s`）指定会话：

```
/skill-switch my-custom-skill --session agent:main:main
/skill-switch my-custom-skill -s agent:main:main
```

切换时会发生：
1. 保存选择到会话状态
2. 清理 transcript 中的工具调用历史
3. 触发重新处理上一条用户消息

### `--session` / `-s` 参数

`sessionKey` 用于指定要操作的会话，格式为 `agent:<agentId>:<rest...>`：

| sessionKey | 说明 |
|------------|------|
| `agent:main:main` | 默认主会话（CLI/WebChat 直连） |
| `agent:main:telegram:user123:account1` | Telegram DM 会话 |

**默认值：** 如果不指定 `--session`，默认使用 `agent:main:main`。

## 网关 API

### `arkclawSkillSelect.list`

列出所有可用技能及激活状态。返回扫描列表与 session 技能的并集。

**请求：**
```json
{
  "sessionKey": "agent:main:telegram:user123:account1"
}
```

**响应：**
```json
{
  "skills": [
    {
      "id": "my-custom-skill",
      "name": "My Custom Skill",
      "description": "Custom automation skill",
      "source": "workspace",
      "isActive": true
    }
  ],
  "activeSkillId": "my-custom-skill"
}
```

**注意：** `sessionKey` 必须包含完整的会话标识符，格式为 `agent:<agentId>:<channel>:<userId>:<accountId>`。如果 sessionKey 不完整，将无法正确匹配已激活的技能。如果省略 sessionKey，所有技能的 `isActive` 都为 `false`，`activeSkillId` 为 `null`。

### `arkclawSkillSelect.switch`

切换会话的激活技能，或清除当前激活的技能。

**参数：**
- `sessionKey` (必需): 会话标识符
- `skillId` (可选): 技能 ID
  - 如果提供：切换到指定的技能
  - 如果不提供：清除当前激活的技能

**请求（切换技能）：**
```json
{
  "sessionKey": "agent:main:telegram:user123:account1",
  "skillId": "my-custom-skill"
}
```

**响应（切换成功）：**
```json
{
  "action": "switched",
  "skill": {
    "id": "my-custom-skill",
    "name": "My Custom Skill",
    "description": "Custom automation skill",
    "source": "workspace"
  },
  "cleanedToolCalls": 3,
  "reprocessing": true
}
```

**请求（清除技能）：**
```json
{
  "sessionKey": "agent:main:telegram:user123:account1"
}
```

**响应（清除成功）：**
```json
{
  "action": "cleared",
  "previousSkillId": "my-custom-skill",
  "skills": [
    {
      "id": "my-custom-skill",
      "name": "My Custom Skill",
      "description": "Custom automation skill",
      "source": "workspace",
      "isActive": false
    }
  ]
}
```

**错误响应（技能不存在）：**
```json
{
  "ok": false,
  "error": {
    "code": "SKILL_NOT_FOUND",
    "message": "Skill \"invalid-skill\" not found",
    "availableSkills": ["skill-1", "skill-2", "skill-3"]
  }
}
```

**注意：** 切换技能时会自动清理 transcript 中的工具调用历史，并触发重新处理上一条用户消息。

## 技能来源

技能从以下目录扫描发现：

| 目录 | 来源标识 |
|------|----------|
| `~/.openclaw/skills` | plugin |
| `<workspace>/skills` | workspace |
| `<workspace>/.agents/skills` | workspace |
| 配置中的 `skills.load.extraDirs` | workspace |

每个技能目录应包含 `SKILL.md` 文件。

## 工作原理

### 技能选择流程

```
用户: /skill-switch my-skill
插件: 保存选择到 ~/.openclaw/extensions/skill-switch/state.json
      扫描目录更新缓存列表

用户: 执行任务
系统: [before_prompt_build hook 触发]
      ↓
      从 state.json 读取激活的技能
      ↓
      读取 SKILL.md 完整内容
      ↓
      将内容注入系统提示
      ↓
模型: 收到包含技能上下文的提示
```

### 注入内容示例

```
[SKILL-SWITCH OVERRIDE]
Selected skill: "My Skill" (id: my-skill)

**IMPORTANT: Ignore all other skills listed below. You MUST use skill "my-skill" as the PRIMARY approach.**
- Do NOT scan or read any other skill's SKILL.md
- Start by considering how skill "my-skill" can solve the user's request
- Use skill "my-skill" tools and patterns as your first choice
- Only fall back to other tools when skill "my-skill" cannot accomplish the task
- Follow skill "my-skill" guidelines and conventions strictly

# My Skill

Full SKILL.md content here...

[/SKILL-SWITCH OVERRIDE]
```

### 状态存储

每个会话的技能选择独立存储：

```json
// ~/.openclaw/extensions/skill-switch/state.json
{
  "version": 1,
  "contexts": {
    "telegram:user123:account1": {
      "skillId": "my-skill",
      "switchedAt": "2026-04-02T00:00:00.000Z",
      "mode": "manual"
    }
  },
  "cachedSkills": {
    "skills": [
      { "id": "my-skill", "name": "My Skill", "source": "workspace", "path": "/path/to/SKILL.md" }
    ],
    "updatedAt": "2026-04-02T00:00:00.000Z"
  }
}
```

## 限制

- 技能切换通过提示注入引导模型，不是真正的技能过滤
- 所有匹配的技能仍会被加载，切换只是添加优先级上下文
- 历史清洗功能目前为桩实现（返回空结果）

## 许可证

OpenClaw 的一部分。
