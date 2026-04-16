#!/bin/bash

# 北飘落津项目 - Git 自动推送脚本
# 用法：./git-push.sh "你的提交信息"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 进入项目目录
cd /home/admin/.openclaw/workspace || exit 1

echo -e "${YELLOW}=== 北飘落津项目 Git 推送脚本 ===${NC}"

# 检查是否有修改
if git diff --quiet && git diff --cached --quiet; then
    echo -e "${YELLOW}没有检测到文件修改。${NC}"
    read -p "是否强制提交？(y/n): " force_commit
    if [ "$force_commit" != "y" ]; then
        echo "退出。"
        exit 0
    fi
fi

# 获取提交信息
if [ -z "$1" ]; then
    echo -e "${YELLOW}请输入提交信息：${NC}"
    read -p "> " commit_msg
else
    commit_msg="$1"
fi

# 如果没有提交信息，使用默认值
if [ -z "$commit_msg" ]; then
    commit_msg="update: 更新项目文件"
fi

echo ""
echo -e "${YELLOW}--- 提交信息 ---${NC}"
echo -e "${GREEN}$commit_msg${NC}"
echo ""

read -p "确认提交并推送？(y/n): " confirm
if [ "$confirm" != "y" ]; then
    echo "退出。"
    exit 0
fi

echo ""
echo -e "${YELLOW}--- 开始提交 ---${NC}"

# 添加所有文件
git add .

# 提交
git commit -m "$commit_msg"

# 推送
git push

echo ""
echo -e "${GREEN}=== 推送完成！ ===${NC}"
echo -e "查看仓库：https://github.com/zhengchen712-cpu/openclaw"
