"""
game.py - 游戏局面生成模块

该模块负责生成德州扑克训练场景：
- 随机生成手牌和公共牌
- 分配玩家位置
- 模拟对手动作
- 管理筹码信息
"""

import random
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from cards import Card, Deck

# 街道定义
STREETS = ['preflop', 'flop', 'turn', 'river']
STREET_NAMES = {
    'preflop': '翻牌前',
    'flop': '翻牌',
    'turn': '转牌',
    'river': '河牌'
}

# 公共牌数量
STREET_COMMUNITY_CARDS = {
    'preflop': 0,
    'flop': 3,
    'turn': 4,
    'river': 5
}

# 位置定义
POSITIONS = ['UTG', 'CO', 'BTN', 'SB', 'BB']
POSITION_NAMES = {
    'UTG': 'Under The Gun (枪口位)',
    'CO': 'Cut Off (关煞位)',
    'BTN': 'Button (庄位)',
    'SB': 'Small Blind (小盲)',
    'BB': 'Big Blind (大盲)'
}

# 对手动作
OPPONENT_ACTIONS = ['check', 'bet', 'raise']
ACTION_NAMES = {
    'check': '过牌',
    'bet': '下注',
    'raise': '加注'
}


@dataclass
class GameState:
    """
    游戏状态类
    
    存储当前局面的所有信息
    """
    # 手牌
    hole_cards: List[Card]
    # 公共牌
    community_cards: List[Card]
    # 街道
    street: str
    # 位置
    position: str
    # 有效筹码 (BB)
    effective_stack: int
    # 底池大小 (BB)
    pot_size: float
    # 对手动作
    opponent_action: str
    # 对手下注大小 (BB)
    opponent_bet_size: float
    
    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            'hole_cards': [c.to_dict() for c in self.hole_cards],
            'community_cards': [c.to_dict() for c in self.community_cards],
            'street': self.street,
            'street_name': STREET_NAMES[self.street],
            'position': self.position,
            'position_name': POSITION_NAMES[self.position],
            'effective_stack': self.effective_stack,
            'pot_size': self.pot_size,
            'opponent_action': self.opponent_action,
            'opponent_action_name': ACTION_NAMES[self.opponent_action],
            'opponent_bet_size': self.opponent_bet_size
        }


class GameGenerator:
    """
    游戏场景生成器
    
    负责随机生成训练用的德州扑克局面
    """
    
    def __init__(self, effective_stack: int = 100):
        """
        初始化生成器
        
        Args:
            effective_stack: 有效筹码深度 (BB)
        """
        self.effective_stack = effective_stack
        self.deck = Deck()
    
    def generate(
        self,
        street: Optional[str] = None,
        position: Optional[str] = None
    ) -> GameState:
        """
        生成一个随机局面
        
        Args:
            street: 指定街道，None 则随机
            position: 指定位置，None 则随机
        
        Returns:
            GameState 对象
        """
        # 重置并洗牌
        self.deck.reset()
        self.deck.shuffle()
        
        # 选择街道
        if street is None:
            street = random.choice(STREETS)
        elif street not in STREETS:
            raise ValueError(f"Invalid street: {street}")
        
        # 选择位置
        if position is None:
            position = random.choice(POSITIONS)
        elif position not in POSITIONS:
            raise ValueError(f"Invalid position: {position}")
        
        # 发手牌
        hole_cards = self.deck.deal(2)
        
        # 发公共牌
        community_count = STREET_COMMUNITY_CARDS[street]
        community_cards = self.deck.deal(community_count) if community_count > 0 else []
        
        # 生成底池大小（根据街道）
        pot_size = self._generate_pot_size(street)
        
        # 生成对手动作
        opponent_action, opponent_bet_size = self._generate_opponent_action(
            street, pot_size
        )
        
        return GameState(
            hole_cards=hole_cards,
            community_cards=community_cards,
            street=street,
            position=position,
            effective_stack=self.effective_stack,
            pot_size=pot_size,
            opponent_action=opponent_action,
            opponent_bet_size=opponent_bet_size
        )
    
    def _generate_pot_size(self, street: str) -> float:
        """
        根据街道生成合理的底池大小
        
        Args:
            street: 当前街道
        
        Returns:
            底池大小 (BB)
        """
        # 不同街道的基础底池
        base_pots = {
            'preflop': 2.5,   # 只有盲注
            'flop': 6.5,      # 翻前有加注
            'turn': 15.0,     # 翻牌有下注
            'river': 35.0     # 转牌有下注
        }
        
        base = base_pots[street]
        # 添加一些随机变化
        variation = random.uniform(0.8, 1.5)
        
        return round(base * variation, 1)
    
    def _generate_opponent_action(
        self, 
        street: str, 
        pot_size: float
    ) -> tuple:
        """
        生成对手动作
        
        Args:
            street: 当前街道
            pot_size: 当前底池
        
        Returns:
            (动作类型, 下注大小)
        """
        # 动作权重（偏向 check 和 bet，减少 raise）
        weights = [0.4, 0.4, 0.2]  # check, bet, raise
        
        action = random.choices(OPPONENT_ACTIONS, weights=weights)[0]
        
        if action == 'check':
            bet_size = 0
        elif action == 'bet':
            # 下注大小：50% - 100% 底池
            bet_size = round(pot_size * random.uniform(0.5, 1.0), 1)
        else:  # raise
            # 加注大小：底池 + 额外加注
            bet_size = round(pot_size * random.uniform(1.0, 1.5), 1)
        
        return action, bet_size


class ActionOptions:
    """
    动作选项生成器
    
    根据当前局面生成可用的动作选项
    """
    
    @staticmethod
    def get_options(game_state: GameState) -> List[dict]:
        """
        获取当前可用的动作选项
        
        Args:
            game_state: 当前游戏状态
        
        Returns:
            动作选项列表
        """
        options = []
        pot = game_state.pot_size
        opponent_action = game_state.opponent_action
        opponent_bet = game_state.opponent_bet_size
        
        if opponent_action == 'check':
            # 对手过牌：可以过牌或下注
            options.append({
                'action': 'check',
                'display': 'Check (过牌)',
                'bet_size': 0
            })
            options.append({
                'action': 'bet_half',
                'display': f'Bet 1/2 Pot ({round(pot * 0.5, 1)} BB)',
                'bet_size': round(pot * 0.5, 1)
            })
            options.append({
                'action': 'bet_pot',
                'display': f'Bet Pot ({round(pot, 1)} BB)',
                'bet_size': round(pot, 1)
            })
        else:
            # 对手下注/加注：可以弃牌、跟注或加注
            options.append({
                'action': 'fold',
                'display': 'Fold (弃牌)',
                'bet_size': 0
            })
            options.append({
                'action': 'call',
                'display': f'Call ({round(opponent_bet, 1)} BB)',
                'bet_size': round(opponent_bet, 1)
            })
            # 加注到 2.5 倍
            raise_size = round(opponent_bet * 2.5, 1)
            options.append({
                'action': 'raise',
                'display': f'Raise ({raise_size} BB)',
                'bet_size': raise_size
            })
        
        return options


# 测试代码
if __name__ == "__main__":
    generator = GameGenerator(effective_stack=100)
    
    # 生成随机局面
    for _ in range(3):
        state = generator.generate()
        print("\n" + "=" * 50)
        print(f"街道: {STREET_NAMES[state.street]}")
        print(f"位置: {POSITION_NAMES[state.position]}")
        print(f"手牌: {state.hole_cards}")
        print(f"公共牌: {state.community_cards}")
        print(f"底池: {state.pot_size} BB")
        print(f"对手动作: {ACTION_NAMES[state.opponent_action]}")
        if state.opponent_bet_size > 0:
            print(f"对手下注: {state.opponent_bet_size} BB")
        
        # 获取可用动作
        options = ActionOptions.get_options(state)
        print(f"\n可用动作:")
        for opt in options:
            print(f"  - {opt['display']}")
