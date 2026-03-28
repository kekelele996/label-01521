"""
cards.py - 扑克牌基础模块

该模块定义了扑克牌的基本数据结构和操作：
- Card: 单张牌的表示
- Deck: 一副牌的管理
- 相关辅助函数
"""

import random
from dataclasses import dataclass
from typing import List, Tuple

# 花色定义 (Suits)
# s=spade(黑桃), h=heart(红心), d=diamond(方块), c=club(梅花)
SUITS = ['s', 'h', 'd', 'c']
SUIT_NAMES = {
    's': '♠',  # Spade 黑桃
    'h': '♥',  # Heart 红心
    'd': '♦',  # Diamond 方块
    'c': '♣'   # Club 梅花
}

# 点数定义 (Ranks)
# 2-10, J=11, Q=12, K=13, A=14
RANKS = list(range(2, 15))  # 2-14
RANK_NAMES = {
    2: '2', 3: '3', 4: '4', 5: '5', 6: '6', 7: '7', 8: '8', 9: '9',
    10: 'T', 11: 'J', 12: 'Q', 13: 'K', 14: 'A'
}

# 反向映射：字符串到数字
RANK_VALUES = {v: k for k, v in RANK_NAMES.items()}


@dataclass
class Card:
    """
    扑克牌类
    
    Attributes:
        rank: 点数 (2-14, 其中 14=A)
        suit: 花色 ('s', 'h', 'd', 'c')
    """
    rank: int
    suit: str
    
    def __str__(self) -> str:
        """返回牌的字符串表示，如 'A♠' """
        return f"{RANK_NAMES[self.rank]}{SUIT_NAMES[self.suit]}"
    
    def __repr__(self) -> str:
        return self.__str__()
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Card):
            return False
        return self.rank == other.rank and self.suit == other.suit
    
    def __hash__(self) -> int:
        return hash((self.rank, self.suit))
    
    def to_dict(self) -> dict:
        """转换为字典格式，用于 JSON 序列化"""
        return {
            'rank': RANK_NAMES[self.rank],
            'suit': self.suit,
            'display': str(self)
        }
    
    @classmethod
    def from_string(cls, card_str: str) -> 'Card':
        """
        从字符串创建 Card 对象
        
        Args:
            card_str: 如 'As' (黑桃A), 'Th' (红心10)
        
        Returns:
            Card 对象
        """
        if len(card_str) != 2:
            raise ValueError(f"Invalid card string: {card_str}")
        
        rank_char = card_str[0].upper()
        suit_char = card_str[1].lower()
        
        if rank_char not in RANK_VALUES:
            raise ValueError(f"Invalid rank: {rank_char}")
        if suit_char not in SUITS:
            raise ValueError(f"Invalid suit: {suit_char}")
        
        return cls(rank=RANK_VALUES[rank_char], suit=suit_char)


class Deck:
    """
    一副扑克牌（52张）
    
    管理牌的洗牌、发牌等操作
    """
    
    def __init__(self):
        """初始化一副完整的 52 张牌"""
        self.cards: List[Card] = []
        self.reset()
    
    def reset(self):
        """重置牌组为完整的 52 张"""
        self.cards = [
            Card(rank=r, suit=s)
            for s in SUITS
            for r in RANKS
        ]
    
    def shuffle(self):
        """洗牌"""
        random.shuffle(self.cards)
    
    def deal(self, num: int = 1) -> List[Card]:
        """
        发牌
        
        Args:
            num: 要发的牌数
        
        Returns:
            发出的牌列表
        
        Raises:
            ValueError: 如果牌不够
        """
        if num > len(self.cards):
            raise ValueError(f"Not enough cards. Requested: {num}, Available: {len(self.cards)}")
        
        dealt = self.cards[:num]
        self.cards = self.cards[num:]
        return dealt
    
    def remove(self, cards: List[Card]):
        """
        从牌组中移除指定的牌
        
        Args:
            cards: 要移除的牌列表
        """
        for card in cards:
            if card in self.cards:
                self.cards.remove(card)
    
    def __len__(self) -> int:
        return len(self.cards)


def parse_cards(cards_str: str) -> List[Card]:
    """
    解析卡牌字符串
    
    Args:
        cards_str: 如 "AsKs" 或 "As Ks" 或 "As,Ks"
    
    Returns:
        Card 对象列表
    """
    # 移除空格和逗号
    cards_str = cards_str.replace(' ', '').replace(',', '')
    
    # 每两个字符是一张牌
    cards = []
    for i in range(0, len(cards_str), 2):
        if i + 1 < len(cards_str):
            cards.append(Card.from_string(cards_str[i:i+2]))
    
    return cards


# 测试代码
if __name__ == "__main__":
    # 测试 Card
    card = Card(rank=14, suit='s')
    print(f"Card: {card}")
    print(f"Dict: {card.to_dict()}")
    
    # 测试 Deck
    deck = Deck()
    print(f"Deck size: {len(deck)}")
    
    deck.shuffle()
    hand = deck.deal(2)
    print(f"Hand: {hand}")
    print(f"Remaining: {len(deck)}")
    
    # 测试字符串解析
    parsed = parse_cards("AsKs")
    print(f"Parsed: {parsed}")
