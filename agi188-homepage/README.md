# AGI188 - 智能工具平台

一站式业务工具集，密码+邀请码双重验证保护。

## 工具列表

| 子域名 | 工具 | 状态 |
|--------|------|------|
| tool.agi188.work | 线索导入模板生成 | ✅ |
| cover.agi188.work | 小红书封面生成 | ✅ |
| data.agi188.work | 商机数据处理 | ✅ |

## 验证方式

- **密码登录：** 管理员使用
- **邀请码：** 可分发给团队成员，支持设置过期时间
- 认证有效期 24 小时（localStorage 存储）

## 部署

1. GitHub 创建仓库 `agi188-homepage`
2. 推送代码
3. Vercel 导入部署
4. Cloudflare 添加 A/CNAME 记录指向 Vercel
5. 绑定域名 `agi188.work`

## 设计稿

打开 `design-spec.html` 查看完整设计标注。

## 技术栈

- 纯前端 HTML + CSS + JavaScript
- 零后端依赖
- Vercel 部署    
