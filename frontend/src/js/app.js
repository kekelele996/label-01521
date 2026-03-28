/**
 * 德州扑克决策训练器 - 前端交互逻辑
 * 
 * 功能：
 * - 与后端 API 通信
 * - 渲染游戏界面
 * - 处理用户交互
 * - 显示分析结果
 */

// API 基础地址
// - Docker/nginx 部署时（端口80）使用相对路径代理
// - 本地开发时直接请求后端
const isNginxProxy = window.location.port === '80' || 
    (window.location.port === '' && window.location.protocol === 'http:');
const API_BASE = isNginxProxy ? '/api' : 'http://localhost:5001/api';

console.log('API_BASE:', API_BASE, 'port:', window.location.port);

// DOM 元素引用
const elements = {
    // 牌展示区
    holeCards: document.getElementById('hole-cards'),
    communityCards: document.getElementById('community-cards'),
    
    // 信息显示
    streetInfo: document.getElementById('street-info'),
    positionInfo: document.getElementById('position-info'),
    potInfo: document.getElementById('pot-info'),
    stackInfo: document.getElementById('stack-info'),
    opponentActionInfo: document.getElementById('opponent-action-info'),
    
    // 动作按钮
    actionButtons: document.getElementById('action-buttons'),
    newHandBtn: document.getElementById('new-hand-btn'),
    
    // 弹窗
    resultModal: document.getElementById('result-modal'),
    closeModalBtn: document.getElementById('close-modal-btn'),
    
    // 结果显示
    equityProgress: document.getElementById('equity-progress'),
    equityPercent: document.getElementById('equity-percent'),
    playerActionResult: document.getElementById('player-action-result'),
    handTypeResult: document.getElementById('hand-type-result'),
    recommendedActionResult: document.getElementById('recommended-action-result'),
    decisionQuality: document.getElementById('decision-quality'),
    explanationText: document.getElementById('explanation-text'),
    winCount: document.getElementById('win-count'),
    loseCount: document.getElementById('lose-count'),
    tieCount: document.getElementById('tie-count'),
    
    // 加载遮罩
    loadingOverlay: document.getElementById('loading-overlay')
};

// 当前游戏状态
let currentGameState = null;

/**
 * 初始化应用
 */
function init() {
    // 绑定事件
    elements.newHandBtn.addEventListener('click', handleNewHand);
    elements.closeModalBtn.addEventListener('click', closeModal);
    
    // 点击弹窗外部关闭
    elements.resultModal.addEventListener('click', (e) => {
        if (e.target === elements.resultModal) {
            closeModal();
        }
    });
    
    // 加载第一手牌
    handleNewHand();
}

/**
 * 发起 API 请求
 */
async function apiRequest(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE}${endpoint}`, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'API 请求失败');
        }
        
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

/**
 * 处理发新手牌
 */
async function handleNewHand() {
    try {
        showLoading();
        
        // 请求新局面
        const data = await apiRequest('/new-hand');
        currentGameState = data;
        
        // 更新界面
        renderGameState(data);
        
        hideLoading();
    } catch (error) {
        hideLoading();
        alert('获取新局面失败: ' + error.message);
    }
}

/**
 * 渲染游戏状态
 */
function renderGameState(state) {
    // 渲染手牌
    renderCards(elements.holeCards, state.hole_cards, 2);
    
    // 渲染公共牌（根据街道显示不同数量）
    renderCommunityCards(state.community_cards, state.street);
    
    // 更新信息面板
    elements.streetInfo.textContent = state.street_name;
    elements.positionInfo.textContent = state.position;
    elements.potInfo.textContent = `${state.pot_size} BB`;
    elements.stackInfo.textContent = `${state.effective_stack} BB`;
    
    // 对手动作
    let opponentText = state.opponent_action_name;
    if (state.opponent_bet_size > 0) {
        opponentText += ` (${state.opponent_bet_size} BB)`;
    }
    elements.opponentActionInfo.textContent = opponentText;
    
    // 渲染动作按钮
    renderActionButtons(state.action_options);
}

/**
 * 渲染扑克牌
 */
function renderCards(container, cards, expectedCount) {
    container.innerHTML = '';
    
    for (let i = 0; i < expectedCount; i++) {
        if (i < cards.length) {
            const card = cards[i];
            container.appendChild(createCardElement(card));
        } else {
            // 占位符
            const placeholder = document.createElement('div');
            placeholder.className = 'card card-placeholder';
            placeholder.textContent = '?';
            container.appendChild(placeholder);
        }
    }
}

/**
 * 渲染公共牌（带街道逻辑）
 */
function renderCommunityCards(cards, street) {
    elements.communityCards.innerHTML = '';
    
    // 根据街道确定应该显示的牌数
    const streetCardCounts = {
        'preflop': 0,
        'flop': 3,
        'turn': 4,
        'river': 5
    };
    
    const expectedCount = 5; // 始终显示5个位置
    const actualCards = streetCardCounts[street] || 0;
    
    for (let i = 0; i < expectedCount; i++) {
        if (i < cards.length && i < actualCards) {
            const card = cards[i];
            elements.communityCards.appendChild(createCardElement(card));
        } else {
            // 占位符（未翻开的牌）
            const placeholder = document.createElement('div');
            placeholder.className = 'card card-placeholder';
            placeholder.textContent = '?';
            elements.communityCards.appendChild(placeholder);
        }
    }
}

/**
 * 创建单张牌的 DOM 元素
 */
function createCardElement(card) {
    const cardDiv = document.createElement('div');
    
    // 判断颜色（红色或黑色）
    const isRed = card.suit === 'h' || card.suit === 'd';
    cardDiv.className = `card ${isRed ? 'red' : 'black'}`;
    
    // 花色符号
    const suitSymbols = {
        's': '♠',
        'h': '♥',
        'd': '♦',
        'c': '♣'
    };
    
    cardDiv.innerHTML = `
        <span class="card-rank">${card.rank}</span>
        <span class="card-suit">${suitSymbols[card.suit]}</span>
    `;
    
    return cardDiv;
}

/**
 * 渲染动作按钮
 */
function renderActionButtons(options) {
    elements.actionButtons.innerHTML = '';
    
    options.forEach(option => {
        const btn = document.createElement('button');
        btn.className = `action-btn ${getButtonClass(option.action)}`;
        btn.textContent = option.display;
        btn.dataset.action = option.action;
        btn.dataset.betSize = option.bet_size;
        
        btn.addEventListener('click', () => handleAction(option));
        
        elements.actionButtons.appendChild(btn);
    });
}

/**
 * 获取按钮的样式类
 */
function getButtonClass(action) {
    const classMap = {
        'check': 'check',
        'fold': 'fold',
        'call': 'call',
        'bet_half': 'bet',
        'bet_pot': 'bet',
        'raise': 'raise'
    };
    return classMap[action] || 'check';
}

/**
 * 处理用户动作
 */
async function handleAction(option) {
    try {
        showLoading();
        
        // 发送评估请求
        const result = await apiRequest('/evaluate', {
            method: 'POST',
            body: JSON.stringify({
                player_action: option.action
            })
        });
        
        hideLoading();
        
        // 显示结果
        showResult(result);
        
    } catch (error) {
        hideLoading();
        alert('评估失败: ' + error.message);
    }
}

/**
 * 显示结果弹窗
 */
function showResult(result) {
    // 更新胜率圆环
    const equity = result.equity;
    const circumference = 2 * Math.PI * 45; // 圆周长
    const offset = circumference - (equity / 100) * circumference;
    
    elements.equityProgress.style.strokeDashoffset = offset;
    
    // 根据胜率设置颜色
    if (equity > 65) {
        elements.equityProgress.style.stroke = '#22c55e'; // 绿色
    } else if (equity >= 45) {
        elements.equityProgress.style.stroke = '#f59e0b'; // 橙色
    } else {
        elements.equityProgress.style.stroke = '#ef4444'; // 红色
    }
    
    // 动画显示百分比
    animateNumber(elements.equityPercent, 0, equity, 1000);
    
    // 更新结果详情
    elements.playerActionResult.textContent = result.player_action;
    elements.handTypeResult.textContent = result.hand_type;
    elements.recommendedActionResult.textContent = result.recommended_action;
    
    // 决策评价
    const quality = result.decision_quality;
    elements.decisionQuality.className = `decision-quality ${quality.rating}`;
    elements.decisionQuality.innerHTML = `
        <div class="rating">${getRatingEmoji(quality.rating)} ${getRatingText(quality.rating)}</div>
        <div class="comment">${quality.comment}</div>
    `;
    
    // 策略解释
    elements.explanationText.textContent = result.explanation;
    
    // 模拟统计
    elements.winCount.textContent = result.result.win;
    elements.loseCount.textContent = result.result.lose;
    elements.tieCount.textContent = result.result.tie;
    
    // 显示弹窗
    elements.resultModal.classList.remove('hidden');
}

/**
 * 获取评级的 emoji
 */
function getRatingEmoji(rating) {
    const emojis = {
        'excellent': '🎯',
        'okay': '⚠️',
        'bad': '❌'
    };
    return emojis[rating] || '📊';
}

/**
 * 获取评级文本
 */
function getRatingText(rating) {
    const texts = {
        'excellent': '优秀决策',
        'okay': '可以接受',
        'bad': '需要改进'
    };
    return texts[rating] || '决策分析';
}

/**
 * 数字动画
 */
function animateNumber(element, start, end, duration) {
    const startTime = performance.now();
    const diff = end - start;
    
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        // 缓动函数
        const easeOut = 1 - Math.pow(1 - progress, 3);
        const current = start + diff * easeOut;
        
        element.textContent = current.toFixed(1);
        
        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }
    
    requestAnimationFrame(update);
}

/**
 * 关闭弹窗
 */
function closeModal() {
    elements.resultModal.classList.add('hidden');
    
    // 重置胜率圆环
    elements.equityProgress.style.strokeDashoffset = 283;
    elements.equityPercent.textContent = '0';
}

/**
 * 显示加载遮罩
 */
function showLoading() {
    elements.loadingOverlay.classList.remove('hidden');
}

/**
 * 隐藏加载遮罩
 */
function hideLoading() {
    elements.loadingOverlay.classList.add('hidden');
}

// 启动应用
document.addEventListener('DOMContentLoaded', init);
