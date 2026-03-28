"""
hand_evaluator.py - 德州扑克牌型评估模块

该模块实现了德州扑克的牌型判断和比较：
- 评估 5-7 张牌的最佳牌型
- 支持所有标准牌型（皇家同花顺到高牌）
- 提供牌力比较功能

牌型等级（从高到低）：
1. Royal Flush (皇家同花顺)
2. Straight Flush (同花顺)
3. Four of a Kind (四条)
4. Full House (葫芦)
5. Flush (同花)
6. Straight (顺子)
7. Three of a Kind (三条)
8. Two Pair (两对)
9. One Pair (一对)
10. High Card (高牌)
"""

from typing import List, Tuple, Optional
from itertools import combinations
from collections import Counter
from cards import Card, RANKS

# 牌型常量定义
HAND_RANKS = {
    'royal_flush': 10,
    'straight_flush': 9,
    'four_of_kind': 8,
    'full_house': 7,
    'flush': 6,
    'straight': 5,
    'three_of_kind': 4,
    'two_pair': 3,
    'one_pair': 2,
    'high_card': 1
}

# 牌型中文名称
HAND_NAMES = {
    'royal_flush': '皇家同花顺',
    'straight_flush': '同花顺',
    'four_of_kind': '四条',
    'full_house': '葫芦',
    'flush': '同花',
    'straight': '顺子',
    'three_of_kind': '三条',
    'two_pair': '两对',
    'one_pair': '一对',
    'high_card': '高牌'
}


class HandEvaluator:
    """
    牌型评估器
    
    计算给定牌组的最佳 5 张牌组合及其牌力值
    """
    
    @staticmethod
    def evaluate(cards: List[Card]) -> Tuple[int, str, List[int]]:
        """
        评估牌组的牌力
        
        Args:
            cards: 5-7 张牌的列表
        
        Returns:
            (牌型等级, 牌型名称, 踢脚牌列表) 的元组
            牌型等级越高越强
        """
        if len(cards) < 5:
            raise ValueError("Need at least 5 cards to evaluate")
        
        # 如果超过 5 张牌，找出最佳的 5 张组合
        if len(cards) > 5:
            best_hand = None
            best_rank = (-1, [], [])
            
            for combo in combinations(cards, 5):
                hand_list = list(combo)
                rank = HandEvaluator._evaluate_five(hand_list)
                
                # 比较牌力
                if rank[0] > best_rank[0]:
                    best_hand = hand_list
                    best_rank = rank
                elif rank[0] == best_rank[0]:
                    # 相同牌型，比较踢脚牌
                    if rank[2] > best_rank[2]:
                        best_hand = hand_list
                        best_rank = rank
            
            return best_rank
        else:
            return HandEvaluator._evaluate_five(cards)
    
    @staticmethod
    def _evaluate_five(cards: List[Card]) -> Tuple[int, str, List[int]]:
        """
        评估恰好 5 张牌的牌力
        
        Args:
            cards: 5 张牌
        
        Returns:
            (牌型等级, 牌型名称, 踢脚牌)
        """
        ranks = sorted([c.rank for c in cards], reverse=True)
        suits = [c.suit for c in cards]
        
        # 统计点数出现次数
        rank_counts = Counter(ranks)
        count_values = sorted(rank_counts.values(), reverse=True)
        
        # 检查同花
        is_flush = len(set(suits)) == 1
        
        # 检查顺子
        is_straight, straight_high = HandEvaluator._check_straight(ranks)
        
        # 判断牌型
        
        # 同花顺/皇家同花顺
        if is_flush and is_straight:
            if straight_high == 14:  # A 高的同花顺
                return (HAND_RANKS['royal_flush'], 'royal_flush', [14])
            else:
                return (HAND_RANKS['straight_flush'], 'straight_flush', [straight_high])
        
        # 四条
        if count_values == [4, 1]:
            quad_rank = [r for r, c in rank_counts.items() if c == 4][0]
            kicker = [r for r, c in rank_counts.items() if c == 1][0]
            return (HAND_RANKS['four_of_kind'], 'four_of_kind', [quad_rank, kicker])
        
        # 葫芦
        if count_values == [3, 2]:
            trips_rank = [r for r, c in rank_counts.items() if c == 3][0]
            pair_rank = [r for r, c in rank_counts.items() if c == 2][0]
            return (HAND_RANKS['full_house'], 'full_house', [trips_rank, pair_rank])
        
        # 同花
        if is_flush:
            return (HAND_RANKS['flush'], 'flush', ranks)
        
        # 顺子
        if is_straight:
            return (HAND_RANKS['straight'], 'straight', [straight_high])
        
        # 三条
        if count_values == [3, 1, 1]:
            trips_rank = [r for r, c in rank_counts.items() if c == 3][0]
            kickers = sorted([r for r, c in rank_counts.items() if c == 1], reverse=True)
            return (HAND_RANKS['three_of_kind'], 'three_of_kind', [trips_rank] + kickers)
        
        # 两对
        if count_values == [2, 2, 1]:
            pairs = sorted([r for r, c in rank_counts.items() if c == 2], reverse=True)
            kicker = [r for r, c in rank_counts.items() if c == 1][0]
            return (HAND_RANKS['two_pair'], 'two_pair', pairs + [kicker])
        
        # 一对
        if count_values == [2, 1, 1, 1]:
            pair_rank = [r for r, c in rank_counts.items() if c == 2][0]
            kickers = sorted([r for r, c in rank_counts.items() if c == 1], reverse=True)
            return (HAND_RANKS['one_pair'], 'one_pair', [pair_rank] + kickers)
        
        # 高牌
        return (HAND_RANKS['high_card'], 'high_card', ranks)
    
    @staticmethod
    def _check_straight(ranks: List[int]) -> Tuple[bool, int]:
        """
        检查是否为顺子
        
        Args:
            ranks: 排序后的点数列表（降序）
        
        Returns:
            (是否顺子, 顺子最高牌)
        """
        unique_ranks = sorted(set(ranks), reverse=True)
        
        if len(unique_ranks) < 5:
            return False, 0
        
        # 普通顺子检查
        for i in range(len(unique_ranks) - 4):
            if unique_ranks[i] - unique_ranks[i + 4] == 4:
                return True, unique_ranks[i]
        
        # A-2-3-4-5 (轮子) 特殊情况
        # A=14, 5=5, 4=4, 3=3, 2=2
        if set([14, 5, 4, 3, 2]).issubset(set(unique_ranks)):
            return True, 5  # 轮子以 5 为高牌
        
        return False, 0
    
    @staticmethod
    def compare_hands(hand1: List[Card], hand2: List[Card]) -> int:
        """
        比较两手牌的大小
        
        Returns:
            1: hand1 胜
            -1: hand2 胜
            0: 平局
        """
        eval1 = HandEvaluator.evaluate(hand1)
        eval2 = HandEvaluator.evaluate(hand2)
        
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
        
        return 0  # 完全相同


def get_hand_description(hand_type: str) -> str:
    """获取牌型的中文描述"""
    return HAND_NAMES.get(hand_type, '未知牌型')


# 测试代码
if __name__ == "__main__":
    from cards import parse_cards
    
    # 测试各种牌型
    test_cases = [
        ("AsKsQsJsTs", "皇家同花顺"),
        ("9s8s7s6s5s", "同花顺"),
        ("AsAhAdAcKs", "四条"),
        ("AsAhAdKsKh", "葫芦"),
        ("As3s7s9sJs", "同花"),
        ("9s8h7d6c5s", "顺子"),
        ("AsAhAd3s7c", "三条"),
        ("AsAhKsKh3d", "两对"),
        ("AsAh7s3c2d", "一对"),
        ("AsKh7s3c2d", "高牌"),
    ]
    
    for cards_str, expected in test_cases:
        cards = parse_cards(cards_str)
        result = HandEvaluator.evaluate(cards)
        print(f"{cards_str}: {get_hand_description(result[1])} (expected: {expected})")
