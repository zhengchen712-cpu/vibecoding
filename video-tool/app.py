import os
import json
import edge_tts
import asyncio
import tempfile
import zipfile
from datetime import datetime
from flask import Flask, render_template, request, send_file
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Ark API 配置
client = OpenAI(
    api_key=os.getenv('ARK_API_KEY', '2dab1b72-989e-494c-8f58-06b86464e9cd'),
    base_url="https://ark.cn-beijing.volces.com/api/v3"
)

# 系统提示词：生成认知类知识科普视频文案（5层结构）
SCRIPT_PROMPT = """
你是一个专业的认知类知识科普短视频创作者，擅长把复杂概念讲得通俗易懂、有深度、有感染力。

请根据用户提供的话题，生成严格符合以下5层结构的文案，每段30-50字左右，输出5行，每行一段：

【第1段 | 引入层】3个以内贴近生活的现象或问题，引发共鸣，快速抓住注意力
【第2段 | 概念层】清晰定义核心概念，用简洁语言说明其本质
【第3段 | 案例层】1个经典权威案例 + 1个现实贴近案例，用于论证和代入
【第4段 | 映射层】将概念与职场/社交/消费等现实场景关联，指出认知偏差的危害
【第5段 | 升华层】给出具体行动建议或认知升级方向，传递价值感

只输出5段文案内容，不要输出任何标注、解释或额外说明，每行一段。
风格：口语化、有深度、有感染力，适合60-90秒知识科普短视频。
"""

# 配图提示词
IMAGE_PROMPT = """
生成一张水墨风格的哲学意境图，适合做短视频背景。要求：
- 极简构图，大量留白
- 水墨晕染效果，层次丰富
- 色调：黑白灰为主，点缀少量深蓝色
- 氛围：宁静、深邃、有哲思感
- 尺寸：1080x1920（竖屏）
"""

async def generate_tts(text, filename):
    """生成TTS语音"""
    communicate = edge_tts.Communicate(text, "zh-CN-XiaoxiaoNeural")
    await communicate.save(filename)

def generate_script(topic):
    """生成5段式文案"""
    response = client.chat.completions.create(
        model="doubao-seedream-4-5-251128",
        messages=[
            {"role": "system", "content": SCRIPT_PROMPT},
            {"role": "user", "content": f"话题：{topic}"}
        ],
        temperature=0.7
    )
    content = response.choices[0].message.content.strip()
    lines = [line.strip() for line in content.split('\n') if line.strip()]
    return lines[:5]  # 确保只返回5段

def generate_images(script):
    """生成配图"""
    images = []
    for i, _ in enumerate(script):
        # 先用占位图，后面接文生图API
        images.append(f"https://picsum.photos/1080/1920?random={i}")
    return images

def generate_draft_json(script, audio_files, image_files):
    """生成剪映.draft工程文件"""
    # 简化版draft结构，先输出基本的时间轴
    draft = {
        "version": "1.0",
        "title": f"{script[0][:20]}...",
        "timeline": {
            "tracks": []
        }
    }
    
    # 音频轨道
    audio_track = {"type": "audio", "clips": []}
    for i, audio in enumerate(audio_files):
        audio_track["clips"].append({
            "file": audio,
            "start": i * 3000,  # 每段3秒占位
            "duration": 3000
        })
    draft["timeline"]["tracks"].append(audio_track)
    
    # 视频/图片轨道
    video_track = {"type": "video", "clips": []}
    for i, img in enumerate(image_files):
        video_track["clips"].append({
            "file": img,
            "start": i * 3000,
            "duration": 3000
        })
    draft["timeline"]["tracks"].append(video_track)
    
    return draft

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    data = request.json
    topic = data.get('topic', '')
    
    if not topic:
        return {"error": "请输入话题"}, 400
    
    # 1. 生成文案
    script = generate_script(topic)
    
    # 创建临时目录
    with tempfile.TemporaryDirectory() as tmpdir:
        # 2. 生成TTS语音
        audio_files = []
        for i, text in enumerate(script):
            audio_path = os.path.join(tmpdir, f"audio_{i}.mp3")
            asyncio.run(generate_tts(text, audio_path))
            audio_files.append(audio_path)
        
        # 3. 生成配图（先用占位图）
        image_files = generate_images(script)
        
        # 4. 生成draft.json
        draft = generate_draft_json(script, audio_files, image_files)
        draft_path = os.path.join(tmpdir, "draft.json")
        with open(draft_path, 'w', encoding='utf-8') as f:
            json.dump(draft, f, ensure_ascii=False, indent=2)
        
        # 5. 保存脚本txt
        script_path = os.path.join(tmpdir, "script.txt")
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(script))
        
        # 6. 打包ZIP
        zip_path = os.path.join(tmpdir, "video_project.zip")
        with zipfile.ZipFile(zip_path, 'w') as zf:
            zf.write(draft_path, "draft.json")
            zf.write(script_path, "script.txt")
            for i, audio in enumerate(audio_files):
                zf.write(audio, f"audio/audio_{i}.mp3")
        
        return send_file(zip_path, as_attachment=True, download_name=f"{topic}_视频工程.zip")

if __name__ == '__main__':
    app.run(debug=True, port=5000)
