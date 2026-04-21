#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MiniMax 语音生成工具
用法：python tts_minimax.py "要读的文字" 输出文件名.mp3
"""

import os
import sys
import requests
import json

# 从环境变量获取 API Key
MINIMAX_API_KEY = os.environ.get("MINIMAX_API_KEY", "sk-cp-QWtTW2ZfoUy28E5OCzdT2GWTJbnKNKSkvGYkjAFlqSycKAfbbhzGUafvYlxiUNuc2opjio58AO5cIeFqpR4COZRl_E3i-Kknr-yk3XIPNzUa-vmymLTUndY")
MINIMAX_GROUP_ID = os.environ.get("MINIMAX_GROUP_ID", "")

def generate_speech(text, output_file):
    """调用 MiniMax TTS 生成语音"""
    
    url = "https://api.minimax.chat/v1/t2a_v2"
    headers = {
        "Authorization": f"Bearer {MINIMAX_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "speech-01",
        "text": text,
        "voice_id": "male-qn-qingse",  # 清爽男声
        "speed": 1.0,
        "vol": 1.0,
        "pitch": 0
    }
    
    print(f"🔊 正在生成语音... 字数: {len(text)}")
    response = requests.post(url, headers=headers, json=data, timeout=120)
    
    if response.status_code != 200:
        print(f"❌ API 请求失败: {response.status_code} {response.text}")
        return False
    
    result = response.json()
    
    if result.get("base_resp", {}).get("status_code") != 0:
        print(f"❌ 生成失败: {json.dumps(result, indent=2)}")
        return False
    
    # 获取音频文件地址
    audio_url = result.get("data", {}).get("audio")
    if not audio_url:
        print(f"❌ 未找到音频地址")
        return False
    
    # 下载音频
    audio_response = requests.get(audio_url, timeout=60)
    if audio_response.status_code == 200:
        with open(output_file, "wb") as f:
            f.write(audio_response.content)
        print(f"✅ 语音已保存到: {output_file}")
        return True
    else:
        print(f"❌ 下载音频失败: {audio_response.status_code}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python tts_minimax.py \"要读的文字\" [output.mp3]")
        sys.exit(1)
    
    text = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "output.mp3"
    
    success = generate_speech(text, output_file)
    sys.exit(0 if success else 1)
