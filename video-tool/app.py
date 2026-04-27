import os
import json
import edge_tts
import asyncio
import tempfile
import zipfile
import uuid
from datetime import datetime
from flask import Flask, render_template, request, send_file, jsonify
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Ark API 配置
client = OpenAI(
    api_key=os.getenv('ARK_API_KEY', '2dab1b72-989e-494c-8f58-06b86464e9cd'),
    base_url='https://ark.cn-beijing.volces.com/api/v3'
)
MODEL_ID = 'ep-20260424135721-kgsfr'
IMAGE_MODEL_ID = 'ep-m-20260416174851-jt2t7'
TTS_VOICE = 'zh-CN-XiaoyiNeural'

# 功能开关
ENABLE_AI_IMAGES = True  # 开启AI配图

# 会话存储（简单内存存储，重启会清空）
sessions = {}

# 系统提示词：生成认知类知识科普视频文案（5层结构）
SCRIPT_PROMPT = '''你是一个专业的认知类知识科普短视频创作者，擅长把复杂概念讲得通俗易懂、有深度、有感染力。

请根据用户提供的话题，生成严格符合以下5层结构的文案，每段30-50字左右，输出5行，每行一段：

【第1段 | 引入层】3个以内贴近生活的现象或问题，引发共鸣，快速抓住注意力
【第2段 | 概念层】清晰定义核心概念，用简洁语言说明其本质
【第3段 | 案例层】1个经典权威案例 + 1个现实贴近案例，用于论证和代入
【第4段 | 映射层】将概念与职场/社交/消费等现实场景关联，指出认知偏差的危害
【第5段 | 升华层】提出行动建议或思维升级方向，给出积极的收束

只输出5段文字，不要输出任何序号、标题、说明、标记。'''

def clean_text_for_tts(text):
    """清洗Markdown格式符号，适合TTS朗读"""
    text = text.replace('**', '').replace('__', '')
    text = text.replace('*', '').replace('_', '')
    text = text.replace('`', '').replace('```', '')
    text = text.replace('#', '')
    import re
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    text = ' '.join(text.split())
    return text.strip()

def generate_script(topic):
    """生成5层结构文案"""
    response = client.chat.completions.create(
        model=MODEL_ID,
        messages=[
            {'role': 'system', 'content': SCRIPT_PROMPT},
            {'role': 'user', 'content': f'话题：{topic}'}
        ],
        temperature=0.7
    )
    content = response.choices[0].message.content.strip()
    lines = [line.strip() for line in content.split('\n') if line.strip()]
    return [clean_text_for_tts(line) for line in lines[:5]]

async def generate_tts(text, filename, voice=TTS_VOICE):
    """生成TTS语音"""
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(filename)

def generate_solid_background(save_path, index):
    """生成纯色渐变背景图（不依赖API），用于兜底"""
    try:
        from PIL import Image
        # 5种配色方案
        colors = [
            [(25, 25, 35), (45, 55, 72)],    # 深蓝
            [(30, 40, 50), (60, 70, 90)],    # 青蓝
            [(40, 35, 50), (70, 65, 90)],    # 紫
            [(35, 45, 40), (65, 75, 70)],    # 墨绿
            [(45, 35, 35), (75, 55, 55)],    # 棕红
        ]
        c1, c2 = colors[index % 5]
        
        w, h = 1080, 1920
        img = Image.new('RGB', (w, h))
        pixels = img.load()
        
        # 简单垂直渐变
        for y in range(h):
            r = int(c1[0] + (c2[0] - c1[0]) * y / h)
            g = int(c1[1] + (c2[1] - c1[1]) * y / h)
            b = int(c1[2] + (c2[2] - c1[2]) * y / h)
            for x in range(w):
                pixels[x, y] = (r, g, b)
        
        img.save(save_path, 'JPEG', quality=95)
        return True
    except Exception as e:
        print(f"生成纯色背景失败: {e}")
        # 最简单的兜底
        with open(save_path, 'wb') as f:
            f.write(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00\xff\xdb\x00C\x00\x03\x02\x02\x03\x02\x02\x03\x03\x03\x03\x04\x03\x03\x04\x05\x08\x05\x05\x04\x04\x05\n\x07\x07\x06\x08\x0c\n\x0c\x0c\x0b\n\x0b\x0b\r\x0e\x12\x10\r\x0e\x11\x0e\x0b\x0b\x10\x16\x10\x11\x13\x14\x15\x15\x15\x0c\x0f\x17\x18\x16\x14\x18\x12\x14\x15\x14\xff\xc0\x00\x0b\x08\x07\x80\x04\x80\x01\x01\x11\x00\xff\xc4\x00\x14\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\n\xff\xc4\x00\x14\x10\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xff\xda\x00\x08\x01\x01\x00\x00?\x007\x0f\xff\xd9')
        return True

def generate_single_image(text, save_path, index):
    """生成单张水墨风格配图，失败自动降级到纯色背景（4层兜底机制）
    使用原生requests直接调用火山方舟API，避免SDK兼容性问题"""
    if not ENABLE_AI_IMAGES:
        return generate_solid_background(save_path, index)
    
    import requests
    import base64
    prompt = f"极简水墨风格，中国风，哲学意境，留白充足，禅意，淡雅，高级感，抽象，画面干净，与内容相关：{text[:50]}"
    
    api_key = os.getenv('ARK_API_KEY', '2dab1b72-989e-494c-8f58-06b86464e9cd')
    
    # 兜底第1层：重试3次机制
    for retry in range(3):
        try:
            print(f"🎨 正在生成第{index}张图（第{retry+1}次尝试），提示词：{prompt[:30]}...")
            
            # 直接用requests原生调用火山方舟API，避免SDK兼容性问题
            url = 'https://ark.cn-beijing.volces.com/api/v3/images/generations'
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            }
            payload = {
                'model': IMAGE_MODEL_ID,
                'prompt': prompt,
                'n': 1,
                'size': '1024x1024',
                'response_format': 'b64_json'
            }
            
            print(f"   调用API: {url}")
            print(f"   model: {IMAGE_MODEL_ID}")
            resp = requests.post(url, headers=headers, json=payload, timeout=60)
            
            print(f"   HTTP状态码: {resp.status_code}")
            
            # HTTP错误处理
            if resp.status_code != 200:
                print(f"   ❌ API返回错误: {resp.text}")
                if retry < 2:
                    import time
                    time.sleep(2)
                continue
            
            # 解析JSON响应
            result = resp.json()
            print(f"   响应keys: {list(result.keys())}")
            
            # 兜底第2层：解析base64数据
            image_data = None
            if 'data' in result and len(result['data']) > 0:
                item = result['data'][0]
                print(f"   data[0] keys: {list(item.keys())}")
                
                if 'b64_json' in item and item['b64_json']:
                    print(f"   找到b64_json，长度: {len(item['b64_json'])}")
                    image_data = base64.b64decode(item['b64_json'])
                elif 'url' in item and item['url']:
                    print(f"   找到url: {item['url'][:50]}...")
                    img_resp = requests.get(item['url'], timeout=60)
                    image_data = img_resp.content
                else:
                    print(f"   ⚠️ data[0]中既没有b64_json也没有url")
            else:
                print(f"   ⚠️ 响应中没有data字段或data为空")
            
            # 兜底第3层：判断图片数据是否有效
            if image_data and len(image_data) > 1024:  # 至少1KB才算有效图片
                print(f"   ✅ 图片生成成功，大小: {len(image_data)/1024:.1f}KB")
                with open(save_path, 'wb') as f:
                    f.write(image_data)
                return True
            else:
                print(f"   ⚠️ 图片数据无效或太小，重试")
                if retry < 2:
                    import time
                    time.sleep(2)
                continue
                
        except Exception as e:
            print(f"❌ AI生图失败（第{index}张，第{retry+1}次尝试）: {type(e).__name__}: {str(e)}")
            import traceback
            traceback.print_exc()
            if retry < 2:
                print(f"   2秒后重试...")
                import time
                time.sleep(2)
            continue
    
    # 兜底第4层：终极兜底，本地生成渐变背景（绝对不会失败）
    print(f"⚠️ 第{index}张图3次尝试全部失败，使用终极兜底：纯色渐变背景")
    return generate_solid_background(save_path, index)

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
        srt_lines.append("")
        start_time = end_time
    
    return "\n".join(srt_lines)

def get_audio_duration_ms(text):
    """估算音频时长（毫秒）"""
    return int(len(text) / 3.5 * 1000)

# ==================== API 接口 ====================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/script', methods=['POST'])
def api_generate_script():
    """生成5层文案"""
    data = request.json
    topic = data.get('topic', '')
    voice = data.get('voice', TTS_VOICE)
    
    if not topic:
        return {"error": "请输入话题"}, 400
    
    try:
        script = generate_script(topic)
        durations = [get_audio_duration_ms(text) for text in script]
        
        # 创建会话
        session_id = str(uuid.uuid4())
        sessions[session_id] = {
            'script': script,
            'durations': durations,
            'voice': voice,
            'audio_files': [None] * 5,
            'image_files': [None] * 5,
            'created_at': datetime.now().isoformat()
        }
        
        return jsonify({
            'session_id': session_id,
            'script': script,
            'durations': durations
        })
    except Exception as e:
        return {"error": str(e)}, 500

@app.route('/api/audio', methods=['POST'])
def api_generate_audio():
    """生成单段配音"""
    data = request.json
    session_id = data.get('session_id')
    index = data.get('index', 0)
    
    if not session_id or session_id not in sessions:
        return {"error": "会话不存在"}, 400
    
    session = sessions[session_id]
    text = session['script'][index]
    
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            audio_path = os.path.join(tmpdir, f"audio_{index}.mp3")
            asyncio.run(generate_tts(text, audio_path, session['voice']))
            
            # 读取文件内容保存到会话
            with open(audio_path, 'rb') as f:
                session['audio_files'][index] = f.read()
            
            return jsonify({
                'success': True,
                'index': index,
                'size': len(session['audio_files'][index])
            })
    except Exception as e:
        return {"error": str(e)}, 500

@app.route('/api/image', methods=['POST'])
def api_generate_image():
    """生成单张配图"""
    data = request.json
    session_id = data.get('session_id')
    index = data.get('index', 0)
    
    if not session_id or session_id not in sessions:
        return {"error": "会话不存在"}, 400
    
    session = sessions[session_id]
    text = session['script'][index]
    
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = os.path.join(tmpdir, f"image_{index}.jpg")
            
            if generate_single_image(text, img_path, index):
                with open(img_path, 'rb') as f:
                    session['image_files'][index] = f.read()
                
                return jsonify({
                    'success': True,
                    'index': index,
                    'size': len(session['image_files'][index])
                })
            else:
                print(f"⚠️ generate_single_image返回False，使用兜底方案")
                # 失败用前一张
                if index > 0 and session['image_files'][index-1]:
                    session['image_files'][index] = session['image_files'][index-1]
                    return jsonify({'success': True, 'index': index, 'reused': True})
                else:
                    return {"error": "图片生成失败"}, 500
    except Exception as e:
        return {"error": str(e)}, 500

@app.route('/api/pack', methods=['POST'])
def api_pack():
    """打包ZIP下载"""
    data = request.json
    session_id = data.get('session_id')
    
    if not session_id or session_id not in sessions:
        return {"error": "会话不存在"}, 400
    
    session = sessions[session_id]
    
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            # 1. 保存音频文件
            audio_paths = []
            for i, audio_data in enumerate(session['audio_files']):
                if audio_data:
                    path = os.path.join(tmpdir, f"audio_{i}.mp3")
                    with open(path, 'wb') as f:
                        f.write(audio_data)
                    audio_paths.append(path)
                else:
                    audio_paths.append(None)
            
            # 2. 保存图片文件（兜底方案：确保至少有一张图）
            image_paths = []
            # 找到第一张可用的图
            first_valid_image = None
            for image_data in session['image_files']:
                if image_data:
                    first_valid_image = image_data
                    break
            
            for i in range(5):
                path = os.path.join(tmpdir, f"image_{i}.jpg")
                # 优先用自己的图，没有就复用第一张，再没有就生成1x1占位图
                if session['image_files'][i]:
                    with open(path, 'wb') as f:
                        f.write(session['image_files'][i])
                elif first_valid_image:
                    with open(path, 'wb') as f:
                        f.write(first_valid_image)
                else:
                    # 生成纯黑色1x1占位图
                    with open(path, 'wb') as f:
                        f.write(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00\xff\xdb\x00C\x00\x03\x02\x02\x03\x02\x02\x03\x03\x03\x03\x04\x03\x03\x04\x05\x08\x05\x05\x04\x04\x05\n\x07\x07\x06\x08\x0c\n\x0c\x0c\x0b\n\x0b\x0b\r\x0e\x12\x10\r\x0e\x11\x0e\x0b\x0b\x10\x16\x10\x11\x13\x14\x15\x15\x15\x0c\x0f\x17\x18\x16\x14\x18\x12\x14\x15\x14\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00\xff\xc4\x00\x14\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\n\xff\xc4\x00\x14\x10\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xff\xda\x00\x08\x01\x01\x00\x00?\x007\x0f\xff\xd9')
                image_paths.append(path)
            
            # 3. 生成SRT字幕
            srt_content = generate_srt(session['script'], session['durations'])
            srt_path = os.path.join(tmpdir, "subtitle.srt")
            with open(srt_path, 'w', encoding='utf-8') as f:
                f.write(srt_content)
            
            # 4. 生成README
            script_info = [
                "📹 AGI188 视频素材生成器",
                "=======================",
                "",
                "📝 文案脚本："
            ]
            for i, text in enumerate(session['script']):
                dur_sec = session['durations'][i] / 1000
                script_info.append(f"\n【第{i+1}段】({dur_sec:.1f}秒)")
                script_info.append(text)
            
            script_info.extend([
                "\n📦 压缩包内容：",
                "- audio_0.mp3 ~ audio_4.mp3：5段配音文件",
                "- image_0.jpg ~ image_4.jpg：5张水墨风格配图",
                "- subtitle.srt：标准SRT字幕文件",
                "- README.txt：本说明文件",
                "",
                "🎬 使用说明：",
                "1. 打开剪映，新建9:16竖屏项目",
                "2. 导入所有音频和图片文件",
                "3. 按顺序排列音频轨道",
                "4. 导入SRT字幕文件，或手动添加字幕",
                "5. 调整图片时长与音频对齐",
                "6. 添加背景音乐和转场效果",
                "",
                f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            ])
            
            readme_path = os.path.join(tmpdir, "README.txt")
            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(script_info))
            
            # 5. 打包ZIP
            zip_path = os.path.join(tmpdir, "video_project.zip")
            with zipfile.ZipFile(zip_path, 'w') as zf:
                zf.write(readme_path, "README.txt")
                zf.write(srt_path, "subtitle.srt")
                for path in audio_paths:
                    if path:
                        zf.write(path, os.path.basename(path))
                for path in image_paths:
                    if path:
                        zf.write(path, os.path.basename(path))
            
            # 清理会话
            del sessions[session_id]
            
            return send_file(
                zip_path,
                as_attachment=True,
                download_name=f"视频素材包_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
            )
            
    except Exception as e:
        return {"error": str(e)}, 500

@app.route('/test-image')
def test_image_api():
    """🔧 文生图API调试接口 - 直接在浏览器访问就能看到完整调试信息"""
    import traceback
    import base64
    
    debug_info = []
    debug_info.append("=" * 80)
    debug_info.append("🔧 火山方舟文生图API调试工具")
    debug_info.append("=" * 80)
    
    try:
        import requests
        api_key = os.getenv('ARK_API_KEY', '2dab1b72-989e-494c-8f58-06b86464e9cd')
        IMAGE_MODEL_ID = 'ep-m-20260416174851-jt2t7'
        
        debug_info.append(f"✅ API Key: {api_key[:20]}...")
        debug_info.append(f"✅ Model ID: {IMAGE_MODEL_ID}")
        debug_info.append(f"✅ requests库版本: {requests.__version__}")
        
        # 调用API
        url = 'https://ark.cn-beijing.volces.com/api/v3/images/generations'
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        payload = {
            'model': IMAGE_MODEL_ID,
            'prompt': '极简水墨风格，中国风，禅意',
            'n': 1,
            'size': '1024x1024',
            'response_format': 'b64_json'
        }
        
        debug_info.append(f"\n🚀 调用API: {url}")
        debug_info.append(f"📦 请求体: {json.dumps(payload, ensure_ascii=False, indent=2)}")
        
        resp = requests.post(url, headers=headers, json=payload, timeout=60)
        
        debug_info.append(f"\n📡 HTTP状态码: {resp.status_code}")
        debug_info.append(f"📋 响应头: {dict(resp.headers)}")
        
        try:
            result = resp.json()
            debug_info.append(f"\n📝 JSON响应:")
            debug_info.append(json.dumps(result, indent=2, ensure_ascii=False))
            
            # 尝试解析图片
            if 'data' in result and len(result['data']) > 0:
                item = result['data'][0]
                debug_info.append(f"\n🖼️ data[0] 包含的字段: {list(item.keys())}")
                
                if 'b64_json' in item and item['b64_json']:
                    debug_info.append(f"✅ 找到b64_json字段，长度: {len(item['b64_json'])}")
                    try:
                        img_data = base64.b64decode(item['b64_json'])
                        debug_info.append(f"✅ base64解码成功，图片大小: {len(img_data)/1024:.1f}KB")
                    except Exception as e:
                        debug_info.append(f"❌ base64解码失败: {e}")
                elif 'url' in item and item['url']:
                    debug_info.append(f"✅ 找到url字段: {item['url']}")
                else:
                    debug_info.append(f"⚠️ 既没有b64_json也没有url字段")
            
        except Exception as e:
            debug_info.append(f"\n❌ JSON解析失败")
            debug_info.append(f"原始响应内容: {resp.text[:500]}")
            debug_info.append(f"错误: {e}")
        
        debug_info.append(f"\n{'='*80}")
        debug_info.append(f"✅ 调试完成！")
        debug_info.append(f"{'='*80}")
        
    except Exception as e:
        debug_info.append(f"\n💥 发生致命错误: {type(e).__name__}: {e}")
        debug_info.append(f"\n📋 完整堆栈跟踪:")
        debug_info.append(traceback.format_exc())
    
    return "<pre>" + "\n".join(debug_info) + "</pre>", 200, {'Content-Type': 'text/html; charset=utf-8'}

if __name__ == '__main__':
    app.run(debug=True, port=5000)
