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
MODEL_ID = "ep-20260424135721-kgsfr"
IMAGE_MODEL_ID = "ep-m-20260416174851-jt2t7"
TTS_VOICE = "zh-CN-XiaoyiNeural"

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

async def generate_tts(text, filename, voice=TTS_VOICE):
    """生成TTS语音，支持自定义音色"""
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(filename)

def clean_text_for_tts(text):
    """清洗Markdown格式符号，适合TTS朗读"""
    # 移除加粗符号
    text = text.replace('**', '').replace('__', '')
    # 移除斜体符号
    text = text.replace('*', '').replace('_', '')
    # 移除代码符号
    text = text.replace('`', '').replace('```', '')
    # 移除标题符号
    text = text.replace('#', '')
    # 移除链接符号
    import re
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)  # [text](url) → text
    # 移除多余空格
    text = ' '.join(text.split())
    return text.strip()

def generate_script(topic):
    """生成5段式文案"""
    response = client.chat.completions.create(
        model=MODEL_ID,
        messages=[
            {"role": "system", "content": SCRIPT_PROMPT},
            {"role": "user", "content": f"话题：{topic}"}
        ],
        temperature=0.7
    )
    content = response.choices[0].message.content.strip()
    lines = [line.strip() for line in content.split('\n') if line.strip()]
    # 清洗每段文案，移除Markdown格式
    return [clean_text_for_tts(line) for line in lines[:5]]  # 确保只返回5段

def generate_images(script, save_dir):
    """AI生成水墨风格配图（火山方舟文生图）
    返回图片路径列表，每段文案对应一张配图
    """
    import requests
    images = []
    
    for i, text in enumerate(script):
        try:
            # 每张图用对应段落的文案生成，风格统一
            prompt = f"极简水墨风格，中国风，哲学意境，留白充足，禅意，淡雅，高级感，抽象，画面干净，与内容相关：{text[:50]}"
            resp = client.images.generate(
                model=IMAGE_MODEL_ID,
                prompt=prompt,
                n=1,
                size='1920x1920'
            )
            image_url = resp.data[0].url
            
            # 下载图片到本地
            img_path = os.path.join(save_dir, f"image_{i}.jpg")
            r = requests.get(image_url, timeout=60)
            with open(img_path, 'wb') as f:
                f.write(r.content)
            
            images.append(img_path)
            print(f"✅ 第{i+1}张配图生成完成")
            
        except Exception as e:
            print(f"❌ 生成第{i+1}张图片失败: {e}")
            # 失败用前一张图（如果有的话），避免整个流程中断
            if images:
                images.append(images[-1])
            else:
                img_path = os.path.join(save_dir, f"image_{i}.jpg")
                with open(img_path, 'w') as f:
                    f.write(f"Placeholder")
                images.append(img_path)
    
    return images

async def get_audio_duration(text, voice=TTS_VOICE):
    """估算音频时长（按每秒3.5个字估算）"""
    # 中文语速：约3.5字/秒
    return int(len(text) / 3.5 * 1000)

def ms_to_timecode(ms):
    """毫秒转SRT时间码格式：00:00:00,000"""
    ms = int(ms)
    seconds = ms // 1000
    minutes = seconds // 60
    hours = minutes // 60
    return f"{hours:02d}:{minutes%60:02d}:{seconds%60:02d},{ms%1000:03d}"

def generate_srt(script, durations):
    """生成SRT字幕文件，精确时间对齐"""
    srt_lines = []
    start_time = 0
    
    for i, text in enumerate(script):
        end_time = start_time + durations[i]
        srt_lines.append(f"{i+1}")
        srt_lines.append(f"{ms_to_timecode(start_time)} --> {ms_to_timecode(end_time)}")
        srt_lines.append(text)
        srt_lines.append("")  # 空行分隔
        start_time = end_time
    
    return "\n".join(srt_lines)

def generate_draft_json(script, audio_files, image_files, durations):
    """生成剪映.draft工程文件（精确时间轴）"""
    total_time = sum(durations)
    
    # 计算每段的开始时间
    start_times = [0] * 5
    for i in range(1, 5):
        start_times[i] = start_times[i-1] + durations[i-1]
    
    draft = {
        "version": "1.1",
        "title": f"{script[0][:15]}...",
        "total_duration": total_time,
        "fps": 30,
        "resolution": {"width": 1080, "height": 1920},
        "structure": [
            {"name": "引入层", "duration": durations[0]},
            {"name": "概念层", "duration": durations[1]},
            {"name": "案例层", "duration": durations[2]},
            {"name": "映射层", "duration": durations[3]},
            {"name": "升华层", "duration": durations[4]}
        ],
        "timeline": {
            "tracks": []
        }
    }
    
    # 音频轨道：5段配音，精确时间对齐
    audio_track = {
        "type": "audio",
        "name": "配音",
        "clips": []
    }
    for i, audio in enumerate(audio_files):
        audio_track["clips"].append({
            "file": f"audio/audio_{i}.mp3",
            "start": start_times[i],
            "duration": durations[i],
            "layer": i
        })
    draft["timeline"]["tracks"].append(audio_track)
    
    # 视频/图片轨道：5张配图，精确时间对齐
    video_track = {
        "type": "video",
        "name": "画面",
        "clips": []
    }
    for i, img in enumerate(image_files):
        video_track["clips"].append({
            "file": f"images/image_{i}.jpg",
            "start": start_times[i],
            "duration": durations[i],
            "layer": i
        })
    draft["timeline"]["tracks"].append(video_track)
    
    # 字幕轨道
    subtitle_track = {
        "type": "subtitle",
        "name": "字幕",
        "clips": []
    }
    for i, text in enumerate(script):
        subtitle_track["clips"].append({
            "text": text,
            "start": start_times[i],
            "duration": durations[i]
        })
    draft["timeline"]["tracks"].append(subtitle_track)
    
    return draft

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    data = request.json
    topic = data.get('topic', '')
    selected_voice = data.get('voice', TTS_VOICE)
    
    if not topic:
        return {"error": "请输入话题"}, 400
    
    # 创建临时目录
    with tempfile.TemporaryDirectory() as tmpdir:
        try:
            # 1. 生成5层结构文案
            script = generate_script(topic)
            
            # 2. 估算每段音频时长
            durations = []
            for text in script:
                duration = asyncio.run(get_audio_duration(text))
                durations.append(duration)
            
            # 3. 生成TTS语音
            audio_files = []
            for i, text in enumerate(script):
                audio_path = os.path.join(tmpdir, f"audio_{i}.mp3")
                asyncio.run(generate_tts(text, audio_path, selected_voice))
                audio_files.append(audio_path)
            
            # 4. AI生成水墨风格配图
            image_files = generate_images(script, tmpdir)
            
            # 5. 生成draft.json工程文件
            draft = generate_draft_json(script, audio_files, image_files, durations)
            draft_path = os.path.join(tmpdir, "draft.json")
            with open(draft_path, 'w', encoding='utf-8') as f:
                json.dump(draft, f, ensure_ascii=False, indent=2)
            
            # 6. 保存脚本说明
            script_info = [
                f"话题：{topic}",
                f"总时长：{sum(durations)//1000}秒",
                "",
                "【5层结构文案】",
                f"1. 引入层 ({durations[0]//1000}秒)：{script[0]}",
                f"2. 概念层 ({durations[1]//1000}秒)：{script[1]}",
                f"3. 案例层 ({durations[2]//1000}秒)：{script[2]}",
                f"4. 映射层 ({durations[3]//1000}秒)：{script[3]}",
                f"5. 升华层 ({durations[4]//1000}秒)：{script[4]}",
                "",
                "【使用说明】",
                "1. 将ZIP解压到剪映工程目录",
                "2. 打开剪映导入工程",
                "3. 调整BGM和画面细节",
                "4. 导出视频"
            ]
            script_path = os.path.join(tmpdir, "README.txt")
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(script_info))
            
            # 7. 生成SRT字幕文件
            srt_content = generate_srt(script, durations)
            srt_path = os.path.join(tmpdir, "subtitle.srt")
            with open(srt_path, 'w', encoding='utf-8') as f:
                f.write(srt_content)
            
            # 8. 打包ZIP（剪映工程目录结构）
            zip_path = os.path.join(tmpdir, "video_project.zip")
            with zipfile.ZipFile(zip_path, 'w') as zf:
                # 核心工程文件
                zf.write(draft_path, "draft.json")
                zf.write(script_path, "README.txt")
                zf.write(srt_path, "subtitle.srt")
                
                # 音频文件
                for i, audio in enumerate(audio_files):
                    zf.write(audio, f"audio/audio_{i}.mp3")
                
                # AI生成的水墨风格配图
                for i, img_path in enumerate(image_files):
                    if os.path.exists(img_path):
                        zf.write(img_path, f"images/image_{i}.jpg")
            
            return send_file(zip_path, as_attachment=True, download_name=f"{topic}_视频工程.zip")
            
        except Exception as e:
            return {"error": str(e)}, 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
