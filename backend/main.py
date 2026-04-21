#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
寻花令 - FastAPI 后端服务
启动方式: python main.py [端口]
示例: python main.py 8900
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List
import os
import sys
import pick_random

# 获取项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, 'frontend')

# 默认配置
DEFAULT_PORT = 8000
DEFAULT_HOST = "0.0.0.0"

app = FastAPI(title="寻花令 API", version="1.0.0")

# 允许跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
def serve_index():
    """返回前端主页面"""
    index_path = os.path.join(FRONTEND_DIR, 'index.html')
    with open(index_path, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # 修改API_BASE_URL为空字符串，使用相对路径
    html_content = html_content.replace(
        '''const API_BASE_URL = (() => {
            // 自动检测：如果通过 http 访问，使用当前服务器地址
            if (window.location.hostname !== 'localhost' && window.location.hostname !== '127.0.0.1') {
                return `http://${window.location.hostname}:8000`;
            }
            return 'http://localhost:8000';
        })();''',
        '''const API_BASE_URL = '';  // 使用相对路径'''
    )
    return html_content

class PoemResponse(BaseModel):
    id: str
    type: str
    title: str
    author: str
    dynasty: str
    sentence: str
    answer: str
    length: int
    halves: List[str]

class GuessRequest(BaseModel):
    guess: str
    answer: str

class CharStatus(BaseModel):
    char: str
    status: str

class GuessResponse(BaseModel):
    result: List[CharStatus]
    is_correct: bool

@app.get("/api/random", response_model=PoemResponse)
def get_random_poem():
    """获取随机诗词"""
    result = pick_random.pick_random_sentence()
    if result is None:
        return {"error": "No poem found"}
    return result

@app.get("/api/random/wuyan", response_model=PoemResponse)
def get_random_wuyan():
    """获取随机五言诗句"""
    result = pick_random.pick_wuyan()
    if result is None:
        return {"error": "No wuyan poem found"}
    return result

@app.get("/api/random/qiyan", response_model=PoemResponse)
def get_random_qiyan():
    """获取随机七言诗句"""
    result = pick_random.pick_qiyan()
    if result is None:
        return {"error": "No qiyan poem found"}
    return result

@app.post("/api/check", response_model=GuessResponse)
def check_guess(request: GuessRequest):
    """检查猜测结果"""
    guess = request.guess
    answer = request.answer
    
    result = []
    answer_char_counts = {}
    
    for char in answer:
        answer_char_counts[char] = answer_char_counts.get(char, 0) + 1
    
    correct_count = 0
    for i, char in enumerate(guess):
        if i < len(answer) and char == answer[i]:
            result.append({"char": char, "status": "correct"})
            answer_char_counts[char] -= 1
            correct_count += 1
        else:
            result.append({"char": char, "status": "unknown"})
    
    for i, item in enumerate(result):
        if item["status"] == "unknown":
            char = item["char"]
            if answer_char_counts.get(char, 0) > 0:
                result[i]["status"] = "present"
                answer_char_counts[char] -= 1
            else:
                result[i]["status"] = "absent"
    
    is_correct = (correct_count == len(answer) and len(guess) == len(answer))
    return {"result": result, "is_correct": is_correct}

def get_port_from_args():
    """从命令行参数获取端口"""
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
            if 1 <= port <= 65535:
                return port
            print(f"错误: 端口号必须在 1-65535 之间")
        except ValueError:
            print(f"错误: 无效的端口号 '{sys.argv[1]}'")
    return DEFAULT_PORT

if __name__ == "__main__":
    import uvicorn
    
    port = get_port_from_args()
    
    print(f"🌸 寻花令服务启动中...")
    print(f"   访问地址: http://{DEFAULT_HOST}:{port}")
    print(f"   按 Ctrl+C 停止")
    
    uvicorn.run(app, host=DEFAULT_HOST, port=port)
