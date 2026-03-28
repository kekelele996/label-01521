# POST /api/evaluate 接口风险审查报告

## 接口调用链路分析

POST /api/evaluate 接口的完整调用链路如下：

1. **请求接收**：Flask 应用接收客户端 POST 请求到 /api/evaluate 路径
2. **数据验证**：验证请求体是否包含 player_action 参数
3. **状态获取**：从全局变量 `current_game_state` 获取当前游戏状态（手牌、公共牌、对手动作等）
4. **胜率计算**：调用 `EquityCalculator.calculate_equity()` 方法，使用 Monte Carlo 方法计算胜率
5. **推荐生成**：调用 `get_recommendation()` 函数，根据胜率和对手动作生成推荐动作
6. **牌型评估**：如果有公共牌，调用 `HandEvaluator.evaluate()` 评估牌型并获取中文描述
7. **决策评估**：调用 `_evaluate_decision()` 函数，评估玩家决策质量
8. **响应构建**：组装所有结果并返回 JSON 响应

---

## 潜在风险点分析

| 风险描述 | 严重等级 | 涉及文件 | 触发条件 | 修复建议 |
|---------|---------|---------|---------|---------|
| **全局变量并发访问风险**：`current_game_state` 全局变量在多线程/多 worker 环境下存在数据竞争问题。在开发服务器（单进程多线程）中，多个请求会共享同一个变量，导致请求 A 的游戏状态被请求 B 覆盖；在生产环境（多 worker）中，每个 worker 有自己独立的变量副本，导致状态不一致。 | P0 | `backend/app.py` | 并发请求场景下，特别是多个用户同时调用 /api/new-hand 和 /api/evaluate 接口时 | 1. 采用会话存储（如 Redis、Session）替代全局变量<br>2. 使用用户唯一标识（如 user_id）关联游戏状态<br>3. 实现线程安全的状态管理机制 |
| **决策逻辑边界值不一致**：`_evaluate_decision()` 函数的阈值判断（>65%/45%-65%/<45%）与 `get_recommendation()` 函数的推荐逻辑在边界值处理上存在不一致。当胜率恰好为 65% 时，`_evaluate_decision()` 认为是中等牌（进入 `equity >= 45` 分支），而 `get_recommendation()` 认为是强牌（进入 `equity > 65` 分支）。 | P1 | `backend/app.py`, `backend/equity.py` | 当计算出的胜率恰好为 65% 或 45% 时 | 统一边界值判断逻辑，建议都使用半开区间：<br>1. 强牌：equity >= 65<br>2. 中等牌：45 <= equity < 65<br>3. 弱牌：equity < 45<br>确保两个函数的判断逻辑完全一致 |
| **请求参数验证不完整**：接口未对 `player_action` 的有效性进行验证，也未对可选参数 `hole_cards` 和 `community_cards` 进行格式校验。 | P2 | `backend/app.py` | 当客户端发送无效的动作名称或非法格式的卡牌数据时 | 1. 增加对 `player_action` 的白名单验证<br>2. 实现卡牌数据格式校验<br>3. 完善异常处理和错误信息返回 |
| **全局异常捕获风险**：接口使用通用的 `except Exception as e` 捕获所有异常，可能隐藏重要的错误信息，不利于问题排查。 | P2 | `backend/app.py` | 当接口处理过程中发生预期外的异常时 | 1. 移除通用异常捕获，改为捕获特定类型的异常<br>2. 实现细粒度的错误处理和日志记录<br>3. 保留错误堆栈信息便于调试 |
| **Monte Carlo 模拟性能风险**：每次胜率计算都会执行 3000 次模拟，在高并发场景下可能导致服务器 CPU 使用率过高，响应时间变长。 | P2 | `backend/equity.py` | 高并发请求场景下 | 1. 实现模拟结果缓存机制<br>2. 根据负载动态调整模拟次数<br>3. 考虑使用异步任务队列处理计算密集型任务 |
| **卡牌对象比较逻辑风险**：`EquityCalculator.calculate_equity()` 中使用 `set(hole_cards + community_cards)` 来跟踪已使用的牌，这依赖于 `Card` 对象正确实现了 `__hash__` 和 `__eq__` 方法。如果 `Card` 类未正确实现这些方法，可能导致重复卡牌被使用。 | P3 | `backend/equity.py` | 当 `Card` 类的哈希和相等比较逻辑有缺陷时 | 1. 验证 `Card` 类的 `__hash__` 和 `__eq__` 实现<br>2. 考虑使用卡牌的唯一标识符（如字符串表示）来跟踪已使用的牌<br>3. 增加单元测试覆盖卡牌去重逻辑 |

---

## Flask 线程模型分析

### 开发服务器（app.run()）
- **模型**：单进程 + 多线程
- **行为**：所有请求共享同一个 `current_game_state` 变量
- **问题**：线程安全问题严重，请求 A 的状态可能被请求 B 覆盖

### 生产 WSGI（如 Gunicorn）
- **模型**：多进程 + 每进程多线程
- **行为**：每个 worker 进程有独立的 `current_game_state` 变量副本
- **问题**：用户的请求可能被路由到不同的 worker，导致状态不一致

### 修复方向
无论使用哪种服务器，都应该避免使用全局变量存储用户状态。正确的做法是使用：
1. **用户会话**：基于 Cookie 的会话存储
2. **分布式缓存**：如 Redis 存储游戏状态
3. **数据库**：持久化存储游戏状态

---

## 业务逻辑一致性分析

### 边界值场景示例
当胜率为 65% 时：
- `get_recommendation(65, ...)` 会进入 **强牌** 分支（因为 65 不大于 65）
- `_evaluate_decision(..., 65)` 会进入 **中等牌** 分支（因为 65 >= 45）

这会导致：
1. 推荐动作是激进动作（Bet Pot/Raise/Re-raise）
2. 但决策评估逻辑会认为中等牌应该控制底池
3. 产生矛盾的评估结果

### 修复建议
统一判断逻辑，建议：
```python
# equity.py
if equity >= 65:  # 强牌
elif equity >= 45:  # 中等牌
else:  # 弱牌

# app.py
if equity >= 65:  # 强牌
elif equity >= 45:  # 中等牌
else:  # 弱牌
```
