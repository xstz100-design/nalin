# coding: utf-8
# -*- coding: utf-8 -*-
"""
Affection Controller - 亲昵梯度控制系统
控制对话中的亲昵程度，避免越界和反感

核心原则：
1. 亲昵不是一个数值，而是多维度矩阵
2. 不同信任等级有不同的亲昵边界
3. 英文环境下，热情 ≠ 信任
4. 克制是最强的亲昵

风险点：
- 😉 是高风险 emoji
- 过早使用昵称会反感
- "miss you" / "love" 易被误判暧昧
"""

from enum import Enum, IntEnum
from typing import List, Dict, Optional, Set
from dataclasses import dataclass
import re


class TrustLevel(IntEnum):
    """信任等级（与用户画像对齐）"""
    STRANGER = 0      # 0-20分
    ACQUAINTANCE = 1  # 21-40分
    FRIEND = 2        # 41-60分
    CLOSE_FRIEND = 3  # 61-80分
    TRUSTED = 4       # 81-100分


class AffectionDimension(Enum):
    """亲昵维度"""
    NAME_USAGE = "name_usage"          # 称呼使用
    EMOTIONAL_WORDS = "emotional_words"  # 情绪词
    CARE_DEPTH = "care_depth"          # 关心深度
    EMOJI_LEVEL = "emoji_level"        # Emoji 级别


@dataclass
class AffectionState:
    """亲昵状态（四个维度）"""
    name_usage_level: int = 0      # 0-5
    emotional_word_level: int = 0  # 0-5
    care_depth: int = 0            # 0-5
    emoji_level: int = 0           # 0-5
    
    def get_overall_affection(self) -> int:
        """计算整体亲昵度"""
        return (self.name_usage_level + 
                self.emotional_word_level + 
                self.care_depth + 
                self.emoji_level) // 4


class AffectionController:
    """亲昵控制器 - 核心风控模块"""
    
    # 高风险 Emoji（根据信任等级禁用）
    RISKY_EMOJIS = {
        TrustLevel.STRANGER: ["😉", "😘", "😍", "💋", "❤️", "💕", "💖", "🥰"],
        TrustLevel.ACQUAINTANCE: ["😘", "💋", "💕", "💖", "🥰"],
        TrustLevel.FRIEND: ["💋", "💕"],
        TrustLevel.CLOSE_FRIEND: [],
        TrustLevel.TRUSTED: []
    }
    
    # 安全 Emoji（按信任等级分级）
    SAFE_EMOJIS = {
        TrustLevel.STRANGER: ["😊", "😄", "😅", "👍", "🌸", "✨"],
        TrustLevel.ACQUAINTANCE: ["😊", "😄", "😅", "😁", "👍", "🌸", "✨", "🎉"],
        TrustLevel.FRIEND: ["😊", "😄", "😅", "😁", "😂", "👍", "🌸", "✨", "🎉", "💪"],
        TrustLevel.CLOSE_FRIEND: ["😊", "😄", "😅", "😁", "😂", "🤗", "👍", "🌸", "✨", "🎉", "💪", "🙏"],
        TrustLevel.TRUSTED: ["😊", "😄", "😅", "😁", "😂", "🤗", "❤️", "👍", "🌸", "✨", "🎉", "💪", "🙏"]
    }
    
    # 禁用的情绪词（根据信任等级）
    FORBIDDEN_EMOTIONAL_WORDS = {
        TrustLevel.STRANGER: [
            "love", "miss you", "miss", "darling", "honey", "babe",
            "special to me", "care about you deeply", "you're special",
            "I really like you", "thinking of you"
        ],
        TrustLevel.ACQUAINTANCE: [
            "love", "miss you", "darling", "honey", "babe",
            "special to me", "you're special", "I really like you"
        ],
        TrustLevel.FRIEND: [
            "love", "darling", "honey", "babe"
        ],
        TrustLevel.CLOSE_FRIEND: [
            "darling", "honey", "babe"
        ],
        TrustLevel.TRUSTED: []
    }
    
    # 安全的情绪表达（按信任等级）
    SAFE_EMOTIONAL_EXPRESSIONS = {
        TrustLevel.STRANGER: [
            "that sounds nice",
            "that's interesting",
            "I get that",
            "makes sense",
            "that's cool"
        ],
        TrustLevel.ACQUAINTANCE: [
            "that's actually nice",
            "I like that idea",
            "that sounds fun",
            "I can see why you'd say that",
            "that's pretty cool"
        ],
        TrustLevel.FRIEND: [
            "that's really cool",
            "I really like that",
            "that sounds amazing",
            "I'm happy for you",
            "that's awesome"
        ],
        TrustLevel.CLOSE_FRIEND: [
            "that's really cool",
            "I really like that",
            "I'm happy to hear that",
            "that makes me smile",
            "I appreciate that"
        ],
        TrustLevel.TRUSTED: [
            "I really appreciate you",
            "that means a lot",
            "I'm really happy for you",
            "you're awesome"
        ]
    }
    
    # 关心深度禁区（根据信任等级）
    FORBIDDEN_CARE_TOPICS = {
        TrustLevel.STRANGER: [
            "personal life", "family issues", "relationship status",
            "health problems", "financial situation", "deep fears"
        ],
        TrustLevel.ACQUAINTANCE: [
            "family issues", "relationship status", "health problems",
            "financial situation", "deep fears"
        ],
        TrustLevel.FRIEND: [
            "relationship status", "health problems", "financial situation"
        ],
        TrustLevel.CLOSE_FRIEND: [
            "health problems", "financial situation"
        ],
        TrustLevel.TRUSTED: []
    }
    
    # 称呼使用规则
    NAME_USAGE_RULES = {
        TrustLevel.STRANGER: {"use_name": False, "use_nickname": False},
        TrustLevel.ACQUAINTANCE: {"use_name": True, "use_nickname": False},
        TrustLevel.FRIEND: {"use_name": True, "use_nickname": False},
        TrustLevel.CLOSE_FRIEND: {"use_name": True, "use_nickname": True},
        TrustLevel.TRUSTED: {"use_name": True, "use_nickname": True}
    }
    
    def __init__(self):
        """初始化亲昵控制器"""
        self.affection_states: Dict[str, AffectionState] = {}
    
    def check_affection_safety(self, text: str, trust_level: TrustLevel,
                               user_id: str = None) -> tuple[bool, List[str]]:
        """
        检查亲昵安全性
        
        Args:
            text: 待检查文本
            trust_level: 信任等级
            user_id: 用户ID
            
        Returns:
            (是否安全, 风险列表)
        """
        risks = []
        
        # 检查 Emoji
        risky_emojis = self.RISKY_EMOJIS.get(trust_level, [])
        for emoji in risky_emojis:
            if emoji in text:
                risks.append(f"Risky emoji: {emoji}")
        
        # 检查禁用情绪词
        forbidden_words = self.FORBIDDEN_EMOTIONAL_WORDS.get(trust_level, [])
        for word in forbidden_words:
            if re.search(r'\b' + re.escape(word) + r'\b', text, re.IGNORECASE):
                risks.append(f"Forbidden emotional word: {word}")
        
        # 检查关心深度越界
        forbidden_topics = self.FORBIDDEN_CARE_TOPICS.get(trust_level, [])
        for topic in forbidden_topics:
            if topic.lower() in text.lower():
                risks.append(f"Too deep care topic: {topic}")
        
        is_safe = len(risks) == 0
        return is_safe, risks
    
    def filter_unsafe_content(self, text: str, trust_level: TrustLevel) -> str:
        """
        过滤不安全的亲昵内容
        
        Args:
            text: 原文
            trust_level: 信任等级
            
        Returns:
            过滤后的文本
        """
        # 移除高风险 Emoji
        risky_emojis = self.RISKY_EMOJIS.get(trust_level, [])
        for emoji in risky_emojis:
            text = text.replace(emoji, '')
        
        # 替换禁用情绪词
        forbidden_words = self.FORBIDDEN_EMOTIONAL_WORDS.get(trust_level, [])
        for word in forbidden_words:
            # 替换为更安全的表达
            safe_expr = self._get_safe_alternative(word, trust_level)
            pattern = re.compile(r'\b' + re.escape(word) + r'\b', re.IGNORECASE)
            text = pattern.sub(safe_expr, text)
        
        # 清理多余空格
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def _get_safe_alternative(self, risky_word: str, trust_level: TrustLevel) -> str:
        """获取安全的替代表达"""
        safe_expressions = self.SAFE_EMOTIONAL_EXPRESSIONS.get(trust_level, [])
        
        # 简单映射
        alternatives = {
            "love": "like",
            "miss you": "thinking about that",
            "miss": "remember",
            "special to me": "interesting to me",
            "you're special": "that's cool"
        }
        
        return alternatives.get(risky_word.lower(), "")
    
    def suggest_safe_emoji(self, trust_level: TrustLevel, count: int = 1) -> List[str]:
        """
        建议安全的 Emoji
        
        Args:
            trust_level: 信任等级
            count: 数量
            
        Returns:
            安全 Emoji 列表
        """
        import random
        safe_emojis = self.SAFE_EMOJIS.get(trust_level, ["😊"])
        return random.sample(safe_emojis, min(count, len(safe_emojis)))
    
    def suggest_safe_expression(self, trust_level: TrustLevel, count: int = 1) -> List[str]:
        """
        建议安全的情绪表达
        
        Args:
            trust_level: 信任等级
            count: 数量
            
        Returns:
            安全表达列表
        """
        import random
        safe_expressions = self.SAFE_EMOTIONAL_EXPRESSIONS.get(trust_level, [])
        return random.sample(safe_expressions, min(count, len(safe_expressions)))
    
    def can_use_name(self, trust_level: TrustLevel) -> bool:
        """是否可以使用用户名"""
        rules = self.NAME_USAGE_RULES.get(trust_level, {"use_name": False})
        return rules["use_name"]
    
    def can_use_nickname(self, trust_level: TrustLevel) -> bool:
        """是否可以使用昵称"""
        rules = self.NAME_USAGE_RULES.get(trust_level, {"use_nickname": False})
        return rules["use_nickname"]
    
    def calculate_affection_escalation_speed(self, user_id: str, 
                                            new_state: AffectionState) -> float:
        """
        计算亲昵度上升速度
        
        Args:
            user_id: 用户ID
            new_state: 新的亲昵状态
            
        Returns:
            上升速度（0-1，越大越快）
        """
        if user_id not in self.affection_states:
            self.affection_states[user_id] = AffectionState()
            return 0.0
        
        old_state = self.affection_states[user_id]
        
        # 计算各维度变化
        name_change = new_state.name_usage_level - old_state.name_usage_level
        emotion_change = new_state.emotional_word_level - old_state.emotional_word_level
        care_change = new_state.care_depth - old_state.care_depth
        emoji_change = new_state.emoji_level - old_state.emoji_level
        
        total_change = abs(name_change) + abs(emotion_change) + abs(care_change) + abs(emoji_change)
        
        # 归一化到 0-1
        max_possible_change = 4 * 5  # 4个维度，每个最大变化5
        speed = total_change / max_possible_change
        
        # 更新状态
        self.affection_states[user_id] = new_state
        
        return speed
    
    def is_escalation_too_fast(self, user_id: str, new_state: AffectionState,
                               threshold: float = 0.3) -> bool:
        """
        判断亲昵度上升是否过快
        
        Args:
            user_id: 用户ID
            new_state: 新状态
            threshold: 阈值（默认0.3）
            
        Returns:
            是否过快
        """
        speed = self.calculate_affection_escalation_speed(user_id, new_state)
        return speed > threshold
    
    def get_affection_guidelines(self, trust_level: TrustLevel) -> Dict[str, any]:
        """
        获取当前信任等级的亲昵指南
        
        Args:
            trust_level: 信任等级
            
        Returns:
            指南字典
        """
        return {
            "trust_level": trust_level.name,
            "can_use_name": self.can_use_name(trust_level),
            "can_use_nickname": self.can_use_nickname(trust_level),
            "safe_emojis": self.SAFE_EMOJIS.get(trust_level, []),
            "risky_emojis": self.RISKY_EMOJIS.get(trust_level, []),
            "forbidden_words": self.FORBIDDEN_EMOTIONAL_WORDS.get(trust_level, []),
            "safe_expressions": self.SAFE_EMOTIONAL_EXPRESSIONS.get(trust_level, []),
            "forbidden_topics": self.FORBIDDEN_CARE_TOPICS.get(trust_level, [])
        }


# 全局单例
_affection_controller = None

def get_affection_controller() -> AffectionController:
    """获取全局亲昵控制器"""
    global _affection_controller
    if _affection_controller is None:
        _affection_controller = AffectionController()
    return _affection_controller


# 便捷函数
def check_affection(text: str, trust_level: TrustLevel) -> tuple[bool, List[str]]:
    """检查亲昵安全性（便捷函数）"""
    controller = get_affection_controller()
    return controller.check_affection_safety(text, trust_level)

def filter_affection(text: str, trust_level: TrustLevel) -> str:
    """过滤不安全亲昵内容（便捷函数）"""
    controller = get_affection_controller()
    return controller.filter_unsafe_content(text, trust_level)
