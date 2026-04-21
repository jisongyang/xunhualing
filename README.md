# 寻花令 - 诗词猜谜游戏

类似 Wordle 的中文诗词猜测游戏，支持五言(10字)和七言(14字)诗句。

## 项目结构

```
xunhualing_online/
├── backend/
│   ├── main.py          # FastAPI 服务
│   ├── pick_random.py   # 诗词抽取
│   └── requirements.txt
├── frontend/
│   └── index.html       # 游戏页面
└── data/
    └── poetry_processed.json  # 诗词数据
```

## 启动方式

```bash
cd backend
pip install -r requirements.txt
python main.py [端口]
```

| 命令 | 说明 |
|------|------|
| `python main.py` | 使用默认端口 8000 |
| `python main.py 8900` | 使用指定端口 8900 |

然后浏览器访问 `http://服务器IP:端口` 即可。

## 防火墙设置

```bash
# 开放端口（以 8000 为例）
firewall-cmd --add-port=8000/tcp --permanent
firewall-cmd --reload

# 或使用 iptables
iptables -I INPUT -p tcp --dport 8000 -j ACCEPT
```

## 后台运行

```bash
nohup python main.py 8000 > app.log 2>&1 &
```

## 游戏规则

1. 系统随机选择一句五言或七言诗词
2. 玩家有 6 次机会猜测
3. 输入提示：
   - 🟩 绿色：字和位置都正确
   - 🟨 黄色：字存在但位置错误
   - ⬛ 深灰：该字不在答案中
4. 猜对或用完6次机会后游戏结束
