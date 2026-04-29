#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书封面生成器 - AGI188 统一风格
"""

import os
import sys
import subprocess
import uuid
from flask import Flask, request, send_file, jsonify, render_template_string
from werkzeug.utils import secure_filename

app = Flask(__name__)

# 配置
OUTPUT_DIR = "./xiaohongshu-output/web"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# AGI188 统一风格 HTML 模板
INDEX_HTML = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🎨</text></svg>">
<link rel="apple-touch-icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🎨</text></svg>">
<title>小红书封面生成器 - AGI188</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#000;--text:#f5f5f7;--sub:#86868b;--dim:#48484a;--blue:#2997ff;--purple:#bf5af2;--border:#333;--success:#30d158}
html{scroll-behavior:smooth}
body{font-family:-apple-system,BlinkMacSystemFont,'SF Pro Display','Helvetica Neue','Microsoft YaHei',sans-serif;background:var(--bg);color:var(--text);min-height:100vh;-webkit-font-smoothing:antialiased}

/* 导航 */
.nav{position:fixed;top:0;left:0;right:0;z-index:99;background:rgba(0,0,0,0.72);backdrop-filter:saturate(180%) blur(20px);-webkit-backdrop-filter:saturate(180%) blur(20px);border-bottom:1px solid rgba(255,255,255,0.04)}
.nav-in{max-width:960px;margin:0 auto;padding:0 24px;height:48px;display:flex;justify-content:space-between;align-items:center}
.nav-brand{font-size:16px;font-weight:700;letter-spacing:0.02em;text-decoration:none;background:linear-gradient(135deg,var(--blue),var(--purple));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.nav-r{display:flex;align-items:center;gap:20px;list-style:none}
.nav-r a{font-size:12px;color:var(--sub);text-decoration:none;transition:color 0.2s}
.nav-r a:hover{color:var(--text)}

/* 主内容区 */
.main{max-width:700px;margin:0 auto;padding:100px 24px 80px}

/* 头部 */
.hero{text-align:center;margin-bottom:48px}
.hero-icon{font-size:64px;margin-bottom:16px}
.hero h1{font-size:40px;font-weight:700;letter-spacing:-0.03em;margin-bottom:8px;background:linear-gradient(180deg,#f5f5f7,#a1a1a6);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.hero p{font-size:17px;color:var(--sub)}

/* 卡片 */
.card{background:rgba(255,255,255,0.03);border:1px solid var(--border);border-radius:20px;padding:32px;margin-bottom:24px;transition:all 0.3s}
.card:hover{border-color:rgba(41,151,255,0.2)}
.card-head{display:flex;align-items:center;gap:12px;margin-bottom:24px}
.card-icon{width:32px;height:32px;border-radius:10px;background:linear-gradient(135deg,var(--blue),var(--purple),0.1);display:flex;align-items:center;justify-content:center;font-size:18px}
.card-head h3{font-size:18px;font-weight:600}

/* 表单 */
.form-group{margin-bottom:20px}
.form-group label{display:block;margin-bottom:10px;font-size:14px;color:var(--sub)}
input{width:100%;padding:14px 16px;background:rgba(0,0,0,0.3);border:1px solid var(--border);border-radius:12px;font-size:15px;color:var(--text);outline:none;transition:border-color 0.2s}
input:focus{border-color:var(--blue)}
input::placeholder{color:var(--dim)}

/* 按钮 */
.btn{width:100%;padding:16px;border:none;border-radius:980px;background:linear-gradient(135deg,var(--blue),var(--purple));color:#fff;font-size:16px;font-weight:600;cursor:pointer;transition:all 0.3s;letter-spacing:0.02em;margin-top:8px}
.btn:hover{box-shadow:0 8px 30px rgba(41,151,255,0.25);transform:translateY(-1px)}
.btn:disabled{opacity:0.5;cursor:not-allowed;transform:none}

/* 结果预览 */
.result-img{width:100%;border-radius:16px;box-shadow:0 20px 60px rgba(0,0,0,0.4)}
.result-info{text-align:center;margin-top:16px}
.result-info p{font-size:14px;color:var(--sub);margin-bottom:12px}

/* 加载动画 */
.loading{display:inline-block;width:14px;height:14px;border:2px solid var(--sub);border-top-color:transparent;border-radius:50%;animation:spin 0.8s linear infinite;margin-right:8px}
@keyframes spin{to{transform:rotate(360deg)}}

/* 底部 */
.foot{text-align:center;padding:40px 24px 48px;border-top:1px solid rgba(255,255,255,0.04)}
.foot p{font-size:12px;color:var(--dim);letter-spacing:0.02em}

/* 响应式 */
@media(max-width:768px){
    .hero h1{font-size:32px}
    .card{padding:24px}
}
</style>
</head>
<body>

<nav class="nav">
    <div class="nav-in">
        <a href="https://www.agi188.work" class="nav-brand">AGI188</a>
        <ul class="nav-r">
            <li><a href="https://www.agi188.work#tools">返回工具集</a></li>
        </ul>
    </div>
</nav>

<div class="main">
    <div class="hero">
        <div class="hero-icon">🎨</div>
        <h1>小红书封面生成器</h1>
        <p>输入招聘信息 → AI自动生成小红书风格招聘封面</p>
    </div>

    <!-- 输入区域 -->
    <div class="card">
        <div class="card-head">
            <div class="card-icon">📝</div>
            <h3>封面信息</h3>
        </div>
        <div class="form-group">
            <label>主标题（大字）</label>
            <input type="text" id="mainTitle" placeholder="例如：不限经验 带薪培训" value="不限经验 带薪培训">
        </div>
        <div class="form-group">
            <label>副标题（小字）</label>
            <input type="text" id="subTitle" placeholder="例如：找工作的小伙伴看过来" value="找工作的小伙伴看过来">
        </div>
        <div class="form-group">
            <label>标志性建筑（可选）</label>
            <input type="text" id="building" placeholder="例如：天津津塔、天津之眼、北京国贸" value="天津津塔">
        </div>
        <button class="btn" id="generateBtn" onclick="generate()">🚀 生成封面</button>
    </div>

    <!-- 结果区域 -->
    <div class="card" id="resultCard" style="display:none">
        <div class="card-head">
            <div class="card-icon">✅</div>
            <h3>生成结果</h3>
        </div>
        <img id="resultImage" class="result-img" alt="生成的封面">
        <div class="result-info">
            <p>右键保存图片到本地使用</p>
            <button class="btn" onclick="download()">📥 下载图片</button>
        </div>
    </div>

    <div class="foot">
        <p>© 2026 AGI188.WORK · 小红书封面生成器</p>
    </div>
</div>

<script>
let imageUrl = null;

async function generate() {
    const mainTitle = document.getElementById('mainTitle').value.trim();
    const subTitle = document.getElementById('subTitle').value.trim();
    const building = document.getElementById('building').value.trim();

    if (!mainTitle) {
        alert('请输入主标题');
        return;
    }

    const btn = document.getElementById('generateBtn');
    btn.disabled = true;
    btn.innerHTML = '<span class="loading"></span> 生成中...';

    try {
        const res = await fetch('/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ mainTitle, subTitle, building })
        });
        const data = await res.json();
        
        if (data.success) {
            imageUrl = data.url;
            document.getElementById('resultImage').src = imageUrl + '?t=' + Date.now();
            document.getElementById('resultCard').style.display = 'block';
        } else {
            alert('生成失败：' + data.error);
        }
    } catch (e) {
        alert('请求失败：' + e.message);
    }

    btn.disabled = false;
    btn.innerHTML = '🚀 生成封面';
}

function download() {
    if (!imageUrl) return;
    const a = document.createElement('a');
    a.href = imageUrl;
    a.download = '小红书招聘封面_' + new Date().toISOString().slice(0, 10) + '.png';
    a.click();
}
</script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(INDEX_HTML)

@app.route('/generate', methods=['POST'])
def generate():
    try:
        data = request.get_json()
        main_title = data.get('mainTitle', '')
        sub_title = data.get('subTitle', '')
        building = data.get('building', '')

        # 生成唯一文件名
        filename = f"cover_{uuid.uuid4().hex[:8]}.png"
        output_path = os.path.join(OUTPUT_DIR, filename)

        # 调用生成脚本
        script_path = os.path.join(os.path.dirname(__file__), 'xiaohongshu-cover-generator.py')
        
        cmd = [
            sys.executable, script_path,
            '--main-title', main_title,
            '--sub-title', sub_title,
            '--output', output_path
        ]
        
        if building:
            cmd.extend(['--building-text', building])

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

        if result.returncode == 0 and os.path.exists(output_path):
            return jsonify({
                'success': True,
                'url': f'/image/{filename}'
            })
        else:
            return jsonify({
                'success': False,
                'error': result.stderr or '生成脚本执行失败'
            }), 500

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/image/<filename>')
def serve_image(filename):
    filepath = os.path.join(OUTPUT_DIR, secure_filename(filename))
    if os.path.exists(filepath):
        return send_file(filepath, mimetype='image/png')
    return 'Image not found', 404

if __name__ == '__main__':
    print("🚀 小红书封面生成器启动：http://localhost:5003")
    app.run(host='0.0.0.0', port=5003, debug=True)
