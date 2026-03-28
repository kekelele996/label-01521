# 🎰 德州扑克决策训练器

## How to Run

```bash
# 进入项目目录
# 启动服务
docker-compose up --build -d
# 停止服务
docker compose down
```

## 本地启动方式

1. **安装依赖**

后端依赖通过 pip 安装：

```bash
cd backend
pip install -r requirements.txt
```

2. **启动后端**

```bash
cd backend
python app.py
```

3. **启动前端**

你可以直接用 VSCode 的 Live Server、Python simplehttpserver 或其它 http 静态服务器，也可以用 Docker：

```bash
cd frontend
# 方式一：用 Python 的简单 HTTP 服务器（默认为 8080）
python -m http.server 8080

# 或方式二：用 Node.js 的 serve 工具
npx serve . -l 8080
```

4. **访问地址**

- 前端：http://localhost:8081
- 后端：http://localhost:5001


## Services

| 服务 | 地址 | 说明 |
|-----|------|------|
| 前端界面 | http://localhost:8081 | Web 用户界面 |
| 后端 API | http://localhost:5001 | Flask REST API |

## 测试账号

本项目无需登录，直接访问即可使用。

## 题目内容

你是一个经验丰富的全栈开发助手和德州扑克逻辑专家。请帮我从零开始开发一个【德州扑克决策训练工具】。【技术要求】- 后端：Python，使用 Flask- 前端：原生 HTML + CSS + 少量 JavaScript- 不使用数据库，数据可使用内存或 JSON- 代码结构清晰，便于后续扩展【核心目标】该工具用于训练德州扑克中的决策能力，而不是完整对局模拟。【功能需求】1. 后端随机生成一个德州扑克局面，包括：- 玩家手牌（2 张）- 公共牌（支持 Preflop / Flop / Turn / River）- 玩家位置（UTG / CO / BTN / SB / BB）- 有效筹码（默认 100BB）- 对手的简单动作（check / bet / raise）2. 前端页面需要展示：- 当前局面信息（手牌、公共牌、位置）- 可选动作按钮（如 Check / Bet 1/2 Pot / Bet Pot / Fold）- 一个提交按钮3. 玩家选择动作后：- 后端使用 Monte Carlo 方法计算当前胜率（Equity）- 根据胜率给出一个“推荐动作”- 返回结果页面，展示：- 玩家选择的动作- 当前胜率百分比- 推荐动作- 简要文字解释（为什么）4. 胜率判断规则（可简单实现）：- Equity > 65%：建议主动下注- 45% ≤ Equity ≤ 65%：建议控制底池- Equity < 45%：建议 Check 或 Fold【代码要求】- 使用清晰的模块划分（如cards.py/equity.py/app.py）- 所有核心逻辑都使用 Python 实现- 给出完整可运行示例- 在关键逻辑处添加注释，方便学习【额外要求】- 页面样式简洁即可- 所有内容本地运行，不依赖外部服务- 优先保证“正确性”和“可读性”，而不是性能请一步步生成代码，并说明每个模块的作用。

**【技术要求】**
- 后端：Python，使用 Flask
- 前端：原生 HTML + CSS + 少量 JavaScript
- 不使用数据库，数据可使用内存或 JSON
- 代码结构清晰，便于后续扩展

**【后端依赖说明】**
| 依赖 | 版本 | 用途 |
|-----|------|------|
| Flask | 3.0.0 | Web 框架，提供 REST API |
| Flask-CORS | 4.0.0 | 处理跨域请求（前后端分离部署时需要） |

**【核心目标】**
该工具用于训练德州扑克中的决策能力，而不是完整对局模拟。

**【功能需求】**

1. 后端随机生成一个德州扑克局面，包括：
   - 玩家手牌（2 张）
   - 公共牌（支持 Preflop / Flop / Turn / River）
   - 玩家位置（UTG / CO / BTN / SB / BB）
   - 有效筹码（默认 100BB）
   - 对手的简单动作（check / bet / raise）

2. 前端页面需要展示：
   - 当前局面信息（手牌、公共牌、位置）
   - 可选动作按钮（如 Check / Bet 1/2 Pot / Bet Pot / Fold）
   - 一个提交按钮

3. 玩家选择动作后：
   - 后端使用 Monte Carlo 方法计算当前胜率（Equity）
   - 根据胜率给出一个"推荐动作"
   - 返回结果页面，展示：
     - 玩家选择的动作
     - 当前胜率百分比
     - 推荐动作
     - 简要文字解释（为什么）

4. 胜率判断规则（可简单实现）：
   - Equity > 65%：建议主动下注
   - 45% ≤ Equity ≤ 65%：建议控制底池
   - Equity < 45%：建议 Check 或 Fold

**【代码要求】**
- 使用清晰的模块划分（如 cards.py / equity.py / app.py）
- 所有核心逻辑都使用 Python 实现
- 给出完整可运行示例
- 在关键逻辑处添加注释，方便学习

**【额外要求】**
- 页面样式简洁即可
- 所有内容本地运行，不依赖外部服务
- 优先保证"正确性"和"可读性"，而不是性能

---

## 📖 功能特点

- 🃏 **随机局面生成** - 自动生成真实的德州扑克场景
- 📊 **胜率计算** - 使用 Monte Carlo 模拟计算精确胜率
- 💡 **智能推荐** - 基于胜率给出合理的决策建议
- 📚 **学习反馈** - 详细解释每个决策背后的逻辑

## 📁 项目结构

```
p-1251/
├── backend/                     # Python 后端
│   ├── app.py                  # Flask 主应用
│   ├── cards.py                # 扑克牌基础模块
│   ├── hand_evaluator.py       # 牌型评估模块
│   ├── equity.py               # Monte Carlo 胜率计算
│   ├── game.py                 # 游戏局面生成
│   ├── requirements.txt        # Python 依赖
│   └── Dockerfile
├── frontend/                    # 前端静态文件
│   ├── index.html              # 主页面
│   ├── src/
│   │   ├── css/
│   │   │   └── styles.css      # 样式文件
│   │   └── js/
│   │       └── app.js          # 交互逻辑
│   ├── nginx.conf              # Nginx 配置
│   └── Dockerfile
├── docs/                        # 文档
│   ├── Requirements.md         # 需求文档
│   ├── Roadmap.md              # 开发路线图
│   └── DesignSpec.md           # 设计规范
├── docker-compose.yml          # Docker Compose 配置
└── README.md                   # 本文件
```

## 🧮 核心算法

### 胜率计算（Monte Carlo）

```python
# 简化示意
for _ in range(simulations):
    # 1. 随机发剩余公共牌
    # 2. 随机给对手发手牌
    # 3. 比较双方最终牌力
    # 4. 统计胜/负/平
```

### 决策建议规则

| 胜率范围 | 建议策略 |
|---------|---------|
| > 65% | 主动下注，榨取价值 |
| 45% - 65% | 控制底池，谨慎行事 |
| < 45% | 过牌或弃牌，止损优先 |

## 🔧 API 接口

### GET /api/new-hand
生成新的游戏局面

**参数**（可选）：
- `street`: preflop/flop/turn/river
- `position`: UTG/CO/BTN/SB/BB

### POST /api/evaluate
评估玩家决策

**请求体**：
```json
{
    "player_action": "bet_half"
}
```

## 🎮 使用方法

1. **开始训练** - 点击「发新手牌」生成一个随机局面
2. **分析局面** - 查看你的手牌、公共牌、位置和对手动作
3. **做出决策** - 选择你认为最优的动作（Check/Bet/Fold等）
4. **查看分析** - 系统会计算胜率并给出详细的决策评价

## 📝 开发说明

### 扩展功能建议

- [ ] 添加多人对手支持
- [ ] 实现历史记录和统计
- [ ] 增加更多决策场景
- [ ] 支持自定义手牌输入

### 代码规范

- 使用 Python 类型注解
- 关键函数添加文档字符串
- 模块化设计，职责单一

## 📄 License

MIT License

---

Made with ♠️♥️♦️♣️ for poker enthusiasts
