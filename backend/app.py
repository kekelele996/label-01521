"""
app.py - Flask 主应用模块

提供 RESTful API 接口：
- GET /api/new-hand: 生成新局面
- POST /api/evaluate: 评估玩家决策

这是整个后端的入口文件，负责：
1. 初始化 Flask 应用
2. 配置 CORS 跨域
3. 定义 API 路由
4. 启动服务器
"""

from flask import Flask, jsonify, request
from flask_cors import CORS

from cards import Card, parse_cards
from game import GameGenerator, ActionOptions, STREET_NAMES, POSITION_NAMES, ACTION_NAMES
from equity import EquityCalculator, get_recommendation
from hand_evaluator import HandEvaluator, get_hand_description

# 创建 Flask 应用
app = Flask(__name__)

# 配置 CORS（允许前端跨域请求）
CORS(app)

# 全局游戏生成器实例
game_generator = GameGenerator(effective_stack=100)

# 存储当前局面（简单的内存存储）
current_game_state = None


@app.route('/api/health', methods=['GET'])
def health_check():
    """
    健康检查接口
    
    用于验证服务是否正常运行
    """
    return jsonify({
        'status': 'healthy',
        'service': 'poker-trainer-api'
    })


@app.route('/api/new-hand', methods=['GET'])
def new_hand():
    """
    生成新的手牌/局面
    
    Query Parameters:
        street (optional): 指定街道 (preflop/flop/turn/river)
        position (optional): 指定位置 (UTG/CO/BTN/SB/BB)
    
    Returns:
        {
            "hole_cards": [...],
            "community_cards": [...],
            "street": "flop",
            "position": "BTN",
            "pot_size": 15.0,
            "opponent_action": "bet",
            "opponent_bet_size": 7.5,
            "action_options": [...]
        }
    """
    global current_game_state
    
    # 获取可选参数
    street = request.args.get('street')
    position = request.args.get('position')
    
    try:
        # 生成新局面
        current_game_state = game_generator.generate(
            street=street,
            position=position
        )
        
        # 获取可用动作
        action_options = ActionOptions.get_options(current_game_state)
        
        # 构建响应
        response = current_game_state.to_dict()
        response['action_options'] = action_options
        
        return jsonify(response)
    
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/evaluate', methods=['POST'])
def evaluate():
    """
    评估玩家的决策
    
    Request Body:
        {
            "player_action": "bet_half",  // 玩家选择的动作
            "hole_cards": [...],          // 手牌（可选，如果没有会用当前存储的）
            "community_cards": [...]      // 公共牌（可选）
        }
    
    Returns:
        {
            "player_action": "Bet 1/2 Pot",
            "equity": 62.5,
            "recommended_action": "Bet",
            "explanation": "...",
            "hand_type": "一对",
            "result": {
                "win": 600,
                "lose": 350,
                "tie": 50,
                "simulations": 1000
            }
        }
    """
    global current_game_state
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'Missing request body'}), 400
    
    player_action = data.get('player_action')
    if not player_action:
        return jsonify({'error': 'Missing player_action'}), 400
    
    # 获取手牌和公共牌
    if current_game_state is None:
        return jsonify({'error': 'No active game. Please start a new hand first.'}), 400
    
    hole_cards = current_game_state.hole_cards
    community_cards = current_game_state.community_cards
    opponent_action = current_game_state.opponent_action
    
    try:
        # 计算胜率
        equity_result = EquityCalculator.calculate_equity(
            hole_cards=hole_cards,
            community_cards=community_cards,
            num_opponents=1,
            simulations=3000  # 平衡精度和速度
        )
        
        equity = equity_result['equity']
        
        # 获取推荐动作
        recommendation = get_recommendation(equity, opponent_action)
        
        # 评估当前牌型（如果有公共牌）
        if community_cards:
            all_cards = hole_cards + community_cards
            hand_eval = HandEvaluator.evaluate(all_cards)
            hand_type = get_hand_description(hand_eval[1])
        else:
            hand_type = '等待公共牌'
        
        # 获取玩家动作的显示名称
        action_display = _get_action_display(player_action, current_game_state)
        
        # 判断玩家决策是否合理
        decision_quality = _evaluate_decision(player_action, recommendation['action'], equity)
        
        return jsonify({
            'player_action': action_display,
            'equity': equity,
            'recommended_action': recommendation['action'],
            'confidence': recommendation['confidence'],
            'explanation': recommendation['explanation'],
            'hand_type': hand_type,
            'decision_quality': decision_quality,
            'result': {
                'win': equity_result['win'],
                'lose': equity_result['lose'],
                'tie': equity_result['tie'],
                'simulations': equity_result['simulations']
            }
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def _get_action_display(action: str, game_state) -> str:
    """获取动作的显示名称"""
    action_map = {
        'check': 'Check (过牌)',
        'fold': 'Fold (弃牌)',
        'call': f'Call (跟注 {game_state.opponent_bet_size} BB)',
        'bet_half': f'Bet 1/2 Pot ({round(game_state.pot_size * 0.5, 1)} BB)',
        'bet_pot': f'Bet Pot ({round(game_state.pot_size, 1)} BB)',
        'raise': f'Raise (加注)'
    }
    return action_map.get(action, action)


def _evaluate_decision(player_action: str, recommended: str, equity: float) -> dict:
    """
    评估玩家决策的质量
    
    Returns:
        {
            'rating': 'good'/'okay'/'bad',
            'comment': '评价说明'
        }
    """
    # 简化的决策评估逻辑
    aggressive_actions = ['bet_half', 'bet_pot', 'raise']
    passive_actions = ['check', 'call']
    defensive_actions = ['fold']
    
    player_is_aggressive = player_action in aggressive_actions
    player_is_passive = player_action in passive_actions
    player_folded = player_action in defensive_actions
    
    if equity > 65:
        # 强牌应该激进
        if player_is_aggressive:
            return {'rating': 'excellent', 'comment': '✅ 完美！强牌就应该榨取价值！'}
        elif player_is_passive:
            return {'rating': 'okay', 'comment': '⚠️ 还行，但你的牌很强，可以更激进一些。'}
        else:
            return {'rating': 'bad', 'comment': '❌ 不好！这么强的牌弃牌太可惜了！'}
    
    elif equity >= 45:
        # 中等牌应该控制
        if player_is_passive:
            return {'rating': 'excellent', 'comment': '✅ 很好！中等牌力控制底池是正确的。'}
        elif player_is_aggressive:
            return {'rating': 'okay', 'comment': '⚠️ 可以，但有一定风险，你的牌力并不占绝对优势。'}
        else:
            return {'rating': 'okay', 'comment': '⚠️ 弃牌略显保守，但面对强势对手也可以理解。'}
    
    else:
        # 弱牌应该保守
        if player_folded:
            return {'rating': 'excellent', 'comment': '✅ 明智！弱牌及时止损是正确的。'}
        elif player_is_passive:
            return {'rating': 'okay', 'comment': '⚠️ 还行，但要注意不要被对手持续压榨。'}
        else:
            return {'rating': 'bad', 'comment': '❌ 危险！你的胜率很低，激进打法会亏损。'}


@app.route('/api/hand-info', methods=['GET'])
def hand_info():
    """
    获取当前手牌的信息
    
    Returns:
        当前存储的游戏状态
    """
    global current_game_state
    
    if current_game_state is None:
        return jsonify({'error': 'No active game'}), 404
    
    response = current_game_state.to_dict()
    response['action_options'] = ActionOptions.get_options(current_game_state)
    
    return jsonify(response)


if __name__ == '__main__':
    print("🎰 德州扑克决策训练工具 - 后端服务启动中...")
    print("📍 API 地址: http://localhost:5000")
    print("=" * 50)
    
    # 启动 Flask 服务器
    app.run(
        host='0.0.0.0',  # 允许外部访问（Docker 需要）
        port=5000,
        debug=True
    )
