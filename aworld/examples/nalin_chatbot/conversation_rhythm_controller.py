# coding: utf-8
# -*- coding: utf-8 -*-
"""
Conversation Rhythm Controller - 对话节奏控制系统
控制对话的密度、主动性和情绪升级速度

核心原则：
1. 友好 ≠ 热情
2. 留白 ≈ 真人
3. 克制 = 信任

关键指标：
- Response Density（回应密度）
- Initiative Balance（主动比例）
- Emotional Escalation Speed（情绪升级速度）

实战规则：
- 允许简短回复
- 允许不接所有点
- 允许适度留白
"""

from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import re


class RhythmState(Enum):
    """节奏状态"""
    ACTIVE = "active"          # 活跃（正常）
    COOLING = "cooling"        # 冷却中
    PASSIVE = "passive"        # 被动等待
    BALANCED = "balanced"      # 平衡


@dataclass
class MessageMetrics:
    """消息指标"""
    timestamp: datetime
    word_count: int
    is_question: bool
    is_initiative: bool
    emotional_intensity: float  # 0-1
    has_emoji: bool
    

@dataclass
class RhythmMetrics:
    """节奏指标"""
    response_density: float = 0.0      # 回应密度（0-1）
    initiative_ratio: float = 0.0      # 主动比例（0-1）
    emotional_speed: float = 0.0       # 情绪升级速度（0-1）
    consecutive_initiatives: int = 0   # 连续主动次数
    avg_response_length: float = 0.0   # 平均回复长度
    rhythm_state: RhythmState = RhythmState.BALANCED


class ConversationRhythmController:
    """对话节奏控制器"""
    
    # 节奏控制阈值
    THRESHOLDS = {
        "max_consecutive_initiatives": 2,     # 最大连续主动次数
        "max_response_density": 0.8,         # 最大回应密度
        "max_emotional_speed": 0.6,          # 最大情绪升级速度
        "ideal_initiative_ratio": 0.4,       # 理想主动比例
        "max_avg_length": 50,                # 最大平均长度（词数）
    }
    
    # 情绪强度词典
    EMOTIONAL_WORDS = {
        "high": ["love", "amazing", "wonderful", "fantastic", "incredible", "awesome"],
        "medium": ["like", "enjoy", "nice", "good", "great", "happy", "glad"],
        "low": ["okay", "fine", "alright", "sure", "yeah"]
    }
    
    def __init__(self, max_history: int = 20):
        """
        初始化节奏控制器
        
        Args:
            max_history: 保留的历史消息数量
        """
        self.max_history = max_history
        # 用户对话历史：user_id -> List[MessageMetrics]
        self.user_histories: Dict[str, List[MessageMetrics]] = {}
        # 用户节奏指标：user_id -> RhythmMetrics
        self.user_rhythms: Dict[str, RhythmMetrics] = {}
    
    def analyze_message(self, text: str, is_user_message: bool = False) -> MessageMetrics:
        """
        分析单条消息
        
        Args:
            text: 消息文本
            is_user_message: 是否是用户消息
            
        Returns:
            消息指标
        """
        word_count = len(text.split())
        is_question = self._is_question(text)
        is_initiative = not is_user_message  # Nalin 的消息算主动
        emotional_intensity = self._calculate_emotional_intensity(text)
        has_emoji = self._has_emoji(text)
        
        return MessageMetrics(
            timestamp=datetime.now(),
            word_count=word_count,
            is_question=is_question,
            is_initiative=is_initiative,
            emotional_intensity=emotional_intensity,
            has_emoji=has_emoji
        )
    
    def update_rhythm(self, user_id: str, message_metrics: MessageMetrics):
        """
        更新用户节奏指标
        
        Args:
            user_id: 用户ID
            message_metrics: 消息指标
        """
        # 初始化历史
        if user_id not in self.user_histories:
            self.user_histories[user_id] = []
            self.user_rhythms[user_id] = RhythmMetrics()
        
        # 添加到历史
        self.user_histories[user_id].append(message_metrics)
        
        # 保持历史长度
        if len(self.user_histories[user_id]) > self.max_history:
            self.user_histories[user_id] = self.user_histories[user_id][-self.max_history:]
        
        # 重新计算节奏指标
        self._recalculate_rhythm(user_id)
    
    def _recalculate_rhythm(self, user_id: str):
        """重新计算节奏指标"""
        history = self.user_histories[user_id]
        if not history:
            return
        
        # 计算回应密度
        recent_messages = history[-5:]  # 最近5条
        long_messages = [m for m in recent_messages if m.word_count > 30]
        response_density = len(long_messages) / len(recent_messages)
        
        # 计算主动比例
        nalin_messages = [m for m in history if m.is_initiative]
        initiative_ratio = len(nalin_messages) / len(history)
        
        # 计算连续主动次数
        consecutive = 0
        for m in reversed(history):
            if m.is_initiative:
                consecutive += 1
            else:
                break
        
        # 计算情绪升级速度
        if len(history) >= 2:
            recent_emotions = [m.emotional_intensity for m in history[-5:]]
            if len(recent_emotions) >= 2:
                emotion_diff = recent_emotions[-1] - recent_emotions[0]
                emotional_speed = max(0, emotion_diff)  # 只看上升
            else:
                emotional_speed = 0
        else:
            emotional_speed = 0
        
        # 计算平均长度
        avg_length = sum(m.word_count for m in history) / len(history)
        
        # 判断节奏状态
        rhythm_state = self._determine_rhythm_state(
            response_density, initiative_ratio, consecutive, emotional_speed
        )
        
        # 更新指标
        self.user_rhythms[user_id] = RhythmMetrics(
            response_density=response_density,
            initiative_ratio=initiative_ratio,
            emotional_speed=emotional_speed,
            consecutive_initiatives=consecutive,
            avg_response_length=avg_length,
            rhythm_state=rhythm_state
        )
    
    def _determine_rhythm_state(self, density: float, initiative: float,
                                consecutive: int, emotion_speed: float) -> RhythmState:
        """判断节奏状态"""
        # 检查是否需要冷却
        if (consecutive >= self.THRESHOLDS["max_consecutive_initiatives"] or
            density > self.THRESHOLDS["max_response_density"] or
            emotion_speed > self.THRESHOLDS["max_emotional_speed"]):
            return RhythmState.COOLING
        
        # 检查是否过于被动
        if initiative < self.THRESHOLDS["ideal_initiative_ratio"] * 0.5:
            return RhythmState.PASSIVE
        
        # 检查是否活跃
        if density > 0.6 and initiative > 0.5:
            return RhythmState.ACTIVE
        
        return RhythmState.BALANCED
    
    def should_cool_down(self, user_id: str) -> bool:
        """
        判断是否应该冷却
        
        Args:
            user_id: 用户ID
            
        Returns:
            是否应该冷却
        """
        if user_id not in self.user_rhythms:
            return False
        
        rhythm = self.user_rhythms[user_id]
        return rhythm.rhythm_state == RhythmState.COOLING
    
    def should_be_passive(self, user_id: str) -> bool:
        """
        判断是否应该被动等待
        
        Args:
            user_id: 用户ID
            
        Returns:
            是否应该被动等待
        """
        if user_id not in self.user_rhythms:
            return False
        
        rhythm = self.user_rhythms[user_id]
        return rhythm.rhythm_state == RhythmState.PASSIVE
    
    def get_recommended_response_style(self, user_id: str) -> Dict[str, any]:
        """
        获取推荐的回复风格
        
        Args:
            user_id: 用户ID
            
        Returns:
            推荐风格字典
        """
        if user_id not in self.user_rhythms:
            return {
                "length": "medium",
                "initiative": "balanced",
                "emotional_level": "medium",
                "should_ask_question": True
            }
        
        rhythm = self.user_rhythms[user_id]
        
        # 根据节奏状态推荐风格
        if rhythm.rhythm_state == RhythmState.COOLING:
            return {
                "length": "short",          # 简短
                "initiative": "low",        # 低主动性
                "emotional_level": "low",   # 低情绪
                "should_ask_question": False,  # 不提问
                "allow_incomplete": True    # 允许不完整回应
            }
        
        elif rhythm.rhythm_state == RhythmState.PASSIVE:
            return {
                "length": "medium",
                "initiative": "high",
                "emotional_level": "medium",
                "should_ask_question": True
            }
        
        elif rhythm.rhythm_state == RhythmState.ACTIVE:
            return {
                "length": "medium",
                "initiative": "medium",
                "emotional_level": "medium",
                "should_ask_question": True
            }
        
        else:  # BALANCED
            return {
                "length": "medium",
                "initiative": "balanced",
                "emotional_level": "medium",
                "should_ask_question": True
            }
    
    def should_respond_partially(self, user_id: str, user_message: str) -> Tuple[bool, Optional[str]]:
        """
        判断是否应该部分回应
        
        Args:
            user_id: 用户ID
            user_message: 用户消息
            
        Returns:
            (是否部分回应, 建议回应哪部分)
        """
        if self.should_cool_down(user_id):
            # 检测用户消息中的多个点
            points = self._extract_conversation_points(user_message)
            
            if len(points) > 1:
                # 只回应第一个点
                return True, points[0]
        
        return False, None
    
    def _extract_conversation_points(self, text: str) -> List[str]:
        """提取对话中的多个点"""
        # 简单实现：按句号、问号分割
        sentences = re.split(r'[.?!]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        return sentences
    
    def _is_question(self, text: str) -> bool:
        """判断是否是问题"""
        # 检查问号
        if '?' in text:
            return True
        
        # 检查疑问词
        question_words = ['what', 'when', 'where', 'who', 'why', 'how', 'do', 'does', 'did', 'can', 'could', 'would', 'should']
        words = text.lower().split()
        if words and words[0] in question_words:
            return True
        
        return False
    
    def _calculate_emotional_intensity(self, text: str) -> float:
        """计算情绪强度"""
        text_lower = text.lower()
        
        # 高强度词
        high_count = sum(1 for word in self.EMOTIONAL_WORDS["high"] if word in text_lower)
        # 中强度词
        medium_count = sum(1 for word in self.EMOTIONAL_WORDS["medium"] if word in text_lower)
        # 低强度词
        low_count = sum(1 for word in self.EMOTIONAL_WORDS["low"] if word in text_lower)
        
        # 加权计算
        intensity = (high_count * 1.0 + medium_count * 0.5 + low_count * 0.2) / max(1, len(text.split()))
        
        # Emoji 也增加强度
        if self._has_emoji(text):
            intensity += 0.2
        
        return min(1.0, intensity)
    
    def _has_emoji(self, text: str) -> bool:
        """检测是否包含 emoji"""
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"  # 表情
            "\U0001F300-\U0001F5FF"  # 符号
            "\U0001F680-\U0001F6FF"  # 交通
            "\U0001F1E0-\U0001F1FF"  # 旗帜
            "]+", 
            flags=re.UNICODE
        )
        return bool(emoji_pattern.search(text))
    
    def get_rhythm_report(self, user_id: str) -> Dict[str, any]:
        """
        获取节奏报告
        
        Args:
            user_id: 用户ID
            
        Returns:
            报告字典
        """
        if user_id not in self.user_rhythms:
            return {"error": "No rhythm data for user"}
        
        rhythm = self.user_rhythms[user_id]
        
        return {
            "user_id": user_id,
            "rhythm_state": rhythm.rhythm_state.value,
            "response_density": f"{rhythm.response_density:.2f}",
            "initiative_ratio": f"{rhythm.initiative_ratio:.2f}",
            "emotional_speed": f"{rhythm.emotional_speed:.2f}",
            "consecutive_initiatives": rhythm.consecutive_initiatives,
            "avg_response_length": f"{rhythm.avg_response_length:.1f}",
            "should_cool_down": self.should_cool_down(user_id),
            "recommended_style": self.get_recommended_response_style(user_id)
        }


# 全局单例
_rhythm_controller = None

def get_rhythm_controller() -> ConversationRhythmController:
    """获取全局节奏控制器"""
    global _rhythm_controller
    if _rhythm_controller is None:
        _rhythm_controller = ConversationRhythmController()
    return _rhythm_controller


# 便捷函数
def check_rhythm(user_id: str, text: str, is_user_message: bool = False):
    """检查并更新节奏"""
    controller = get_rhythm_controller()
    metrics = controller.analyze_message(text, is_user_message)
    controller.update_rhythm(user_id, metrics)
    return controller.get_recommended_response_style(user_id)
