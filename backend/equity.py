"""
equity.py - Monte Carlo 胜率计算模块

该模块使用蒙特卡洛模拟来计算德州扑克的胜率（Equity）：
- 随机模拟大量对局
- 统计胜/负/平局次数
- 计算胜率百分比

Monte Carlo 方法的核心思想：
1. 固定已知牌（玩家手牌 + 已翻开的公共牌）
2. 随机发剩余的公共牌
3. 随机给对手发手牌
4. 比较双方最终牌力
5. 重复多次，统计胜率
"""

import random
from typing import List, Tuple, Optional
from cards import Card, Deck
from hand_evaluator import HandEvaluator

# 默认模拟次数
DEFAULT_SIMULATIONS = 5000


class EquityCalculator:
    """
    胜率计算器
    
    使用 Monte Carlo 方法计算玩家的胜率
    """
    
    @staticmethod
    def calculate_equity(
        hole_cards: List[Card],
        community_cards: List[Card],
        num_opponents: int = 1,
        simulations: int = DEFAULT_SIMULATIONS
    ) -> dict:
        """
        计算玩家的胜率
        
        Args:
            hole_cards: 玩家手牌 (2张)
            community_cards: 公共牌 (0-5张)
            num_opponents: 对手数量
            simulations: 模拟次数
        
        Returns:
            包含胜率信息的字典:
            {
                'equity': float,      # 胜率 (0-100)
                'win': int,           # 胜利次数
                'lose': int,          # 失败次数
                'tie': int,           # 平局次数
                'simulations': int    # 总模拟次数
            }
        """
        win_count = 0
        lose_count = 0
        tie_count = 0
        
        # 已使用的牌（不能再出现）
        used_cards = set(hole_cards + community_cards)
        
        # 计算还需要发多少张公共牌
        cards_to_deal = 5 - len(community_cards)
        
        for _ in range(simulations):
            # 创建剩余牌组
            remaining_deck = [
                Card(rank=r, suit=s)
                for s in ['s', 'h', 'd', 'c']
                for r in range(2, 15)
                if Card(rank=r, suit=s) not in used_cards
            ]
            random.shuffle(remaining_deck)
            
            # 发剩余公共牌
            simulated_community = list(community_cards)
            for i in range(cards_to_deal):
                simulated_community.append(remaining_deck.pop())
            
            # 发对手手牌
            opponent_hands = []
            for _ in range(num_opponents):
                opponent_hand = [remaining_deck.pop(), remaining_deck.pop()]
                opponent_hands.append(opponent_hand)
            
            # 评估玩家手牌
            player_full_hand = hole_cards + simulated_community
            player_eval = HandEvaluator.evaluate(player_full_hand)
            
            # 评估所有对手手牌，找最强的
            best_opponent_eval = None
            for opp_hand in opponent_hands:
                opp_full_hand = opp_hand + simulated_community
                opp_eval = HandEvaluator.evaluate(opp_full_hand)
                
                if best_opponent_eval is None:
                    best_opponent_eval = opp_eval
                else:
                    # 比较找最强对手
                    if opp_eval[0] > best_opponent_eval[0]:
                        best_opponent_eval = opp_eval
                    elif opp_eval[0] == best_opponent_eval[0]:
                        if opp_eval[2] > best_opponent_eval[2]:
                            best_opponent_eval = opp_eval
            
            # 比较结果
            result = EquityCalculator._compare_evaluations(player_eval, best_opponent_eval)
            
            if result > 0:
                win_count += 1
            elif result < 0:
                lose_count += 1
            else:
                tie_count += 1
        
        # 计算胜率（胜利 + 平局的一半）
        equity = (win_count + tie_count * 0.5) / simulations * 100
        
        return {
            'equity': round(equity, 2),
            'win': win_count,
            'lose': lose_count,
            'tie': tie_count,
            'simulations': simulations
        }
    
    @staticmethod
    def _compare_evaluations(eval1: Tuple, eval2: Tuple) -> int:
        """
        比较两个评估结果
        
        Returns:
            1: eval1 胜
            -1: eval2 胜
            0: 平局
        """
        # 比较牌型等级
        if eval1[0] > eval2[0]:
            return 1
        elif eval1[0] < eval2[0]:
            return -1
        
        # 牌型相同，比较踢脚牌
        for k1, k2 in zip(eval1[2], eval2[2]):
            if k1 > k2:
                return 1
            elif k1 < k2:
                return -1
        
        return 0


def get_recommendation(equity: float, opponent_action: str) -> dict:
    """
    根据胜率给出推荐动作
    
    Args:
        equity: 胜率百分比
        opponent_action: 对手的动作 ('check', 'bet', 'raise')
    
    Returns:
        推荐信息字典:
        {
            'action': str,        # 推荐动作
            'confidence': str,    # 信心程度
            'explanation': str    # 解释原因
        }
    """
    if equity > 65:
        # 强牌：主动下注
        if opponent_action == 'check':
            action = 'Bet Pot'
            explanation = f'你的胜率高达 {equity}%，属于强牌范畴。对手过牌说明他可能较弱，应该主动价值下注，榨取最大价值。'
        elif opponent_action == 'bet':
            action = 'Raise'
            explanation = f'胜率 {equity}% 非常强势！对手下注正是加注的好机会，可以建立更大的底池。'
        else:  # raise
            action = 'Re-raise'
            explanation = f'即使对手加注，你 {equity}% 的胜率依然占优。可以考虑再加注或全下。'
        
        confidence = 'high'
    
    elif equity >= 45:
        # 中等牌：控制底池
        if opponent_action == 'check':
            action = 'Check'
            explanation = f'胜率 {equity}% 处于中等水平。对手过牌时，建议同样过牌控制底池大小，避免在边缘牌型上冒险。'
        elif opponent_action == 'bet':
            action = 'Call'
            explanation = f'胜率 {equity}% 有一定优势但不明显。对手下注时跟注是合理的，但不宜加注扩大底池。'
        else:  # raise
            action = 'Call/Fold'
            explanation = f'胜率 {equity}% 面对加注较为尴尬。如果加注不大可以跟注，否则考虑弃牌保护筹码。'
        
        confidence = 'medium'
    
    else:
        # 弱牌：保守或弃牌
        if opponent_action == 'check':
            action = 'Check'
            explanation = f'胜率仅 {equity}%，属于弱牌。对手过牌是好消息，跟着过牌等待免费看牌机会。'
        elif opponent_action == 'bet':
            action = 'Fold'
            explanation = f'胜率 {equity}% 较低，面对下注应该弃牌。勉强跟注只会在长期亏损。'
        else:  # raise
            action = 'Fold'
            explanation = f'胜率 {equity}% 明显落后，对手加注表明强势，果断弃牌是最明智的选择。'
        
        confidence = 'high'
    
    return {
        'action': action,
        'confidence': confidence,
        'explanation': explanation
    }


# 测试代码
if __name__ == "__main__":
    from cards import parse_cards
    
    # 测试胜率计算
    hole_cards = parse_cards("AsKs")
    community_cards = parse_cards("Qs Js Ts")  # Flop
    
    print(f"手牌: {hole_cards}")
    print(f"公共牌: {community_cards}")
    
    result = EquityCalculator.calculate_equity(
        hole_cards, 
        community_cards,
        num_opponents=1,
        simulations=1000
    )
    
    print(f"\n胜率计算结果:")
    print(f"  Equity: {result['equity']}%")
    print(f"  Win: {result['win']}")
    print(f"  Lose: {result['lose']}")
    print(f"  Tie: {result['tie']}")
    
    # 测试推荐
    recommendation = get_recommendation(result['equity'], 'bet')
    print(f"\n推荐动作: {recommendation['action']}")
    print(f"解释: {recommendation['explanation']}")
