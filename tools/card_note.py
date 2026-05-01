#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
卡片笔记系统 - Zettelkasten V1.0
功能：
1. 触发词「记录笔记」识别
2. 半自动化标签系统
3. 金句分享风配图生成
4. 相关卡片自动链接
"""

import os
import re
import json
import time
from datetime import datetime
from difflib import SequenceMatcher
from PIL import Image, ImageDraw, ImageFont


class CardNoteSystem:
    """卡片笔记系统核心类"""

    def __init__(self, storage_path="./cards/"):
        self.storage_path = storage_path
        os.makedirs(storage_path, exist_ok=True)
        self.index_file = os.path.join(storage_path, "index.json")

        # 核心标签表 - 自动识别用
        self.core_tags = {
            "创业": ["创业", "项目", "业务", "变现", "收入", "盈利", "商业", "运营"],
            "vibecoding": ["vibe", "coding", "代码", "开发", "编程", "项目", "Vercel", "GitHub"],
            "技术": ["技术", "代码", "API", "接口", "架构", "部署", "服务器", "AI", "模型"],
            "天津就业": ["天津", "招聘", "就业", "找工作", "国企", "事业单位"],
            "冥想": ["冥想", "正念", "呼吸", "放松"],
            "前额叶训练": ["前额叶", "专注力", "舒尔特", "训练"],
            "育儿": ["孩子", "育儿", "陪玩", "情绪", "教育"],
            "家庭": ["家庭", "老婆", "孩子", "家人"],
            "读书": ["读书", "看书", "阅读", "书单"],
            "总结复盘": ["总结", "复盘", "今日", "当日", "回顾"],
            "想法": ["想法", "想到", "灵感", "创意"],
            "待办": ["待办", "todo", "要做", "计划", "安排"],
            "卡片笔记": ["卡片笔记", "Zettelkasten", "笔记", "记录"]
        }

        # 渐变配色表（金句分享风）
        self.gradients = [
            ((102, 126, 234), (118, 75, 162)),  # 紫蓝渐变
            ((252, 74, 26), (247, 183, 51)),    # 橙黄渐变
            ((21, 180, 150), (50, 108, 147)),   # 青绿渐变
            ((15, 32, 67), (82, 18, 128)),      # 深蓝紫渐变
            ((255, 88, 88), (124, 12, 246)),    # 红紫渐变
        ]

        # 加载索引
        self.index = self._load_index()

    def _load_index(self):
        """加载卡片索引"""
        if os.path.exists(self.index_file):
            with open(self.index_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"cards": [], "next_id": 1}

    def _save_index(self):
        """保存卡片索引"""
        with open(self.index_file, 'w', encoding='utf-8') as f:
            json.dump(self.index, f, ensure_ascii=False, indent=2)

    def _generate_card_id(self):
        """生成唯一卡片ID"""
        today = datetime.now().strftime("%Y%m%d")
        card_num = self.index["next_id"]
        self.index["next_id"] += 1
        return f"C{today}{card_num:03d}"

    def _extract_tags(self, content):
        """半自动化标签提取：
        1. 先提取用户手动加的 #标签
        2. 再自动识别核心标签
        """
        tags = set()

        # 1. 提取用户手动加的 #标签
        user_tags = re.findall(r'#([^\s#，。、！？\n]+)', content)
        for tag in user_tags:
            tags.add(tag)
            # 把内容里的#标签去掉，不影响正文
            content = content.replace(f'#{tag}', '')

        # 2. 自动识别核心标签
        content_lower = content.lower()
        for tag, keywords in self.core_tags.items():
            for keyword in keywords:
                if keyword in content_lower:
                    tags.add(tag)
                    break

        # 如果还没有标签，默认给 #想法
        if not tags:
            tags.add("想法")

        return content.strip(), list(tags)

    def _find_related_cards(self, content, tags, max_results=3):
        """找相关卡片，建立双向链接"""
        if len(self.index["cards"]) == 0:
            return []

        # 简单相似度匹配
        related = []
        for card in self.index["cards"]:
            # 标签匹配得分
            tag_score = len(set(tags) & set(card["tags"])) * 10

            # 内容相似度得分
            content_score = int(SequenceMatcher(None, content, card["content"]).ratio() * 50)

            total_score = tag_score + content_score
            if total_score >= 10:  # 阈值，超过才认为相关
                related.append((card["cardId"], total_score))

        # 按得分排序，取前N个
        related.sort(key=lambda x: x[1], reverse=True)
        return [card_id for card_id, score in related[:max_results]]

    def _generate_card_image(self, content, tags, card_id):
        """生成金句分享风配图"""
        # 尺寸：小红书竖版卡片
        width, height = 800, 1000

        # 随机选一个渐变配色
        import random
        color1, color2 = random.choice(self.gradients)

        # 创建渐变背景
        img = Image.new('RGB', (width, height))
        draw = ImageDraw.Draw(img)

        # 绘制渐变
        for y in range(height):
            r = int(color1[0] + (color2[0] - color1[0]) * y / height)
            g = int(color1[1] + (color2[1] - color1[1]) * y / height)
            b = int(color1[2] + (color2[2] - color1[2]) * y / height)
            draw.line([(0, y), (width, y)], fill=(r, g, b))

        # 加载中文字体
        font_path = "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"
        if not os.path.exists(font_path):
            font_path = "fonts/wqy-microhei.ttc"

        try:
            title_font = ImageFont.truetype(font_path, 64)
            content_font = ImageFont.truetype(font_path, 42)
            tag_font = ImageFont.truetype(font_path, 28)
            id_font = ImageFont.truetype(font_path, 24)
        except:
            title_font = ImageFont.load_default(size=64)
            content_font = ImageFont.load_default(size=42)
            tag_font = ImageFont.load_default(size=28)
            id_font = ImageFont.load_default(size=24)

        # 绘制金句（自动换行）
        margin = 80
        max_width = width - 2 * margin
        lines = []
        current_line = ""

        # 简单换行逻辑
        for char in content:
            temp_line = current_line + char
            bbox = draw.textbbox((0, 0), temp_line, font=content_font)
            if bbox[2] - bbox[0] <= max_width:
                current_line = temp_line
            else:
                lines.append(current_line)
                current_line = char
        if current_line:
            lines.append(current_line)

        # 垂直居中
        total_height = len(lines) * 60
        start_y = (height - total_height) // 2

        # 绘制每一行文字
        for i, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line, font=content_font)
            text_width = bbox[2] - bbox[0]
            x = (width - text_width) // 2
            y = start_y + i * 60

            # 文字阴影
            draw.text((x + 2, y + 2), line, font=content_font, fill=(0, 0, 0, 128))
            # 主文字
            draw.text((x, y), line, font=content_font, fill=(255, 255, 255))

        # 绘制标签
        tags_text = "  ".join([f"#{tag}" for tag in tags])
        tags_bbox = draw.textbbox((0, 0), tags_text, font=tag_font)
        tags_x = (width - (tags_bbox[2] - tags_bbox[0])) // 2
        tags_y = height - 150
        draw.text((tags_x, tags_y), tags_text, font=tag_font, fill=(255, 255, 255, 180))

        # 绘制卡片ID
        draw.text((margin, height - 80), f"卡片 {card_id} | ArkClaw", font=id_font, fill=(255, 255, 255, 150))

        # 保存图片
        image_path = os.path.join(self.storage_path, f"{card_id}.png")
        img.save(image_path, "PNG", quality=95)
        return image_path

    def create_card(self, content):
        """创建一张新卡片（轻量化，默认不生成图片）"""
        # 1. 提取标签
        clean_content, tags = self._extract_tags(content)

        # 2. 找相关卡片
        related = self._find_related_cards(clean_content, tags)

        # 3. 生成卡片ID
        card_id = self._generate_card_id()

        # 4. 保存卡片数据
        card_data = {
            "cardId": card_id,
            "content": clean_content,
            "tags": tags,
            "links": related,
            "createdAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        # 5. 反向链接：把这张新卡片加到相关卡片的链接里
        for related_id in related:
            for card in self.index["cards"]:
                if card["cardId"] == related_id:
                    if card_id not in card["links"]:
                        card["links"].append(card_id)
                    break

        # 6. 加入索引
        self.index["cards"].append(card_data)
        self._save_index()

        return card_data

    def generate_card_image(self, card_id):
        """单独生成某张卡片的配图，需要的时候再调用"""
        # 找到卡片
        card = None
        for c in self.index["cards"]:
            if c["cardId"] == card_id:
                card = c
                break

        if not card:
            return None

        # 生成配图
        return self._generate_card_image(card["content"], card["tags"], card_id)

    def search_cards(self, keyword=None, tag=None):
        """搜索卡片"""
        results = self.index["cards"]

        if keyword:
            keyword_lower = keyword.lower()
            results = [c for c in results if keyword_lower in c["content"].lower()]

        if tag:
            results = [c for c in results if tag in c["tags"]]

        return results


# 全局实例
card_system = CardNoteSystem()

# 状态：等待记录模式
waiting_for_content = False


def handle_message(message):
    """处理用户消息，对外接口"""
    global waiting_for_content

    message_lower = message.strip().lower()

    # 1. 触发进入记录模式
    if message_lower in ["记录笔记", "记笔记", "记录", "存一下", "存笔记"]:
        waiting_for_content = True
        return {
            "type": "enter_record_mode",
            "message": "✅ 已进入记录模式，请说内容"
        }

    # 2. 在记录模式下，保存卡片
    if waiting_for_content:
        waiting_for_content = False
        card_data = card_system.create_card(message)

        result = {
            "type": "card_created",
            "card": card_data,
            "message": f"""
📇 卡片已保存 #{card_data['cardId']}

内容：{card_data['content']}

标签：{'  '.join([f'#{t}' for t in card_data['tags']])}

🔗 相关卡片：{'  '.join(card_data['links']) if card_data['links'] else '暂无'}

💡 需要配图，说「生成卡片配图 {card_data['cardId']}」
"""
        }
        return result

    # 3. 单独生成配图
    if message_lower.startswith("生成卡片配图") or message_lower.startswith("配图"):
        # 提取卡片ID
        card_id = message.replace("生成卡片配图", "").replace("配图", "").strip()
        if not card_id:
            return {
                "type": "error",
                "message": "请告诉我卡片ID，例如：生成卡片配图 C20260422001"
            }

        image_path = card_system.generate_card_image(card_id)
        if image_path:
            return {
                "type": "image_generated",
                "card_id": card_id,
                "image_path": image_path,
                "message": f"✅ 配图已生成：{card_id}"
            }
        else:
            return {
                "type": "error",
                "message": f"找不到卡片 {card_id}"
            }

    # 4. 搜索卡片
    if message_lower.startswith("搜索卡片") or message_lower.startswith("找卡片"):
        keyword = message.replace("搜索卡片", "").replace("找卡片", "").strip()
        results = card_system.search_cards(keyword=keyword)
        return {
            "type": "search_result",
            "results": results,
            "message": f"找到 {len(results)} 张相关卡片"
        }

    # 5. 按标签搜
    if message.startswith("#"):
        tag = message[1:].strip()
        results = card_system.search_cards(tag=tag)
        return {
            "type": "search_result",
            "results": results,
            "message": f"找到 {len(results)} 张 #{tag} 标签的卡片"
        }

    # 普通消息，不处理
    return None


# 测试一下
if __name__ == "__main__":
    print("卡片笔记系统 V1.0")
    print("测试：")

    # 测试记录模式
    result = handle_message("记录笔记")
    print(result["message"])

    result = handle_message("种一棵树最好的时间是十年前，其次是现在 #成长 #想法")
    print(result["message"])

    print(f"\n配图已生成：{result['image_path']}")
