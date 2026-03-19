# coding: utf-8
# -*- coding: utf-8 -*-
"""
Human-Likeness Regulator Agent - 拟人调节器
MAS 架构中的关键 Agent，位于 SmartDirector 和 ResponsePolisher 之间

核心职责：
1. 降低"完美感" - 有时候不完美更像人
2. 引入轻微不确定性 - 真人不会每次都100%确定
3. 删除多余解释 - AI 喜欢解释，人类不需要
4. 控制情绪跃迁 - 避免情绪突然从0到100

权力：
- 可否决高分回复
- 可降级完美回答
- 可注入"人类犹豫"

原则：
削弱20%的智能，换取60%的"像人"
"""

from typing import Dict, Optional, List, Tuple
from dataclasses import dataclass
from enum import Enum
import random
import re

from .english_social_register import (
    EnglishRegister, 
    get_register_controller,
    EnglishRegisterController
)
from .affection_controller import (
    TrustLevel, 
    get_affection_controller,
    AffectionController
)
from .conversation_rhythm_controller import (
    get_rhythm_controller,
    ConversationRhythmController
)


class HumanLikenessLevel(Enum):
    """拟人度级别"""
    ROBOTIC = 0      # 机器人
    ARTIFICIAL = 1   # 人工
    NATURAL = 2      # 自然
    AUTHENTIC = 3    # 真实


@dataclass
class RegulationResult:
    """调节结果"""
    original_text: str
    regulated_text: str
    applied_rules: List[str]
    humanlikeness_score: float  # 0-1
    should_send: bool
    rejection_reason: Optional[str] = None


class HumanLikenessRegulatorAgent:
    """
    拟人调节器 Agent
    
    在 MAS 流程中的位置：
    User Input → Director → Quality Scorer → **Regulator** → Polisher → Output
    """
    
    # AI 死亡模式（必须检测并阻止）
    AI_DEATH_PATTERNS = [
        # 过度解释
        r"let me explain",
        r"what i mean is",
        r"to clarify",
        r"in other words",
        
        # 过度确定
        r"i'm absolutely",
        r"i'm completely",
        r"i'm totally",
        r"definitely",
        r"certainly",
        
        # 机械礼貌
        r"thank you for",
        r"i appreciate",
        r"i'm grateful",
        
        # 完美逻辑
        r"firstly.*secondly.*thirdly",
        r"on the one hand.*on the other hand",
        
        # AI 自我暴露
        r"as an ai",
        r"as a chatbot",
        r"i'm programmed to"
    ]
    
    # 人类犹豫/不确定标记
    HUMAN_HESITATIONS = [
        "hmm",
        "well",
        "I think",
        "maybe",
        "probably",
        "kinda",
        "sorta",
        "I guess",
        "not sure but",
    ]
    
    # 过于完美的标志
    PERFECTION_INDICATORS = [
        r"\. First,",
        r"\. Second,",
        r"\. Finally,",
        r"However,",
        r"Moreover,",
        r"Furthermore,",
        r"In conclusion,",
    ]
    
    def __init__(self):
        """初始化拟人调节器"""
        self.register_controller: EnglishRegisterController = get_register_controller()
        self.affection_controller: AffectionController = get_affection_controller()
        self.rhythm_controller: ConversationRhythmController = get_rhythm_controller()
    
    def regulate(self, text: str, user_id: str, trust_level: TrustLevel,
                 conversation_stage: str, quality_score: float = 0.0) -> RegulationResult:
        """
        主调节函数
        
        Args:
            text: 原始回复文本
            user_id: 用户ID
            trust_level: 信任等级
            conversation_stage: 对话阶段
            quality_score: 质量评分（来自 QualityScorer）
            
        Returns:
            调节结果
        """
        applied_rules = []
        regulated_text = text
        
        # Rule 1: 检测 AI 死亡模式
        if self._has_ai_death_pattern(text):
            applied_rules.append("AI_DEATH_PATTERN_DETECTED")
            regulated_text = self._remove_ai_patterns(regulated_text)
        
        # Rule 2: 降低过度完美感
        if self._is_too_perfect(text):
            applied_rules.append("REDUCE_PERFECTION")
            regulated_text = self._reduce_perfection(regulated_text)
        
        # Rule 3: 删除多余解释
        if self._has_excessive_explanation(text):
            applied_rules.append("REMOVE_EXCESSIVE_EXPLANATION")
            regulated_text = self._remove_explanations(regulated_text)
        
        # Rule 4: 检查情绪跃迁
        emotional_jump = self._check_emotional_jump(user_id, text)
        if emotional_jump > 0.5:  # 情绪跳跃过大
            applied_rules.append("SMOOTH_EMOTIONAL_JUMP")
            regulated_text = self._smooth_emotion(regulated_text, emotional_jump)
        
        # Rule 5: 引入人类犹豫（概率性）
        if random.random() < 0.2 and conversation_stage in ["ice_breaking", "engagement_test"]:
            applied_rules.append("ADD_HUMAN_HESITATION")
            regulated_text = self._add_hesitation(regulated_text)
        
        # Rule 6: 亲昵度安全检查
        is_safe, risks = self.affection_controller.check_affection_safety(
            regulated_text, trust_level, user_id
        )
        if not is_safe:
            applied_rules.append(f"AFFECTION_FILTER: {risks}")
            regulated_text = self.affection_controller.filter_unsafe_content(
                regulated_text, trust_level
            )
        
        # Rule 7: 节奏控制
        should_cool = self.rhythm_controller.should_cool_down(user_id)
        if should_cool:
            applied_rules.append("RHYTHM_COOLING")
            regulated_text = self._apply_cooling(regulated_text)
        
        # Rule 8: 高分否决（关键！）
        # 如果质量分过高但不像人，降级处理
        if quality_score > 8.5 and self._sounds_too_smart(text):
            applied_rules.append("HIGH_SCORE_VETO")
            regulated_text = self._dumb_down(regulated_text)
        
        # 计算拟人度
        humanlikeness_score = self._calculate_humanlikeness(regulated_text)
        
        # 决定是否发送
        should_send = self._should_send(regulated_text, humanlikeness_score)
        rejection_reason = None if should_send else "Humanlikeness too low"
        
        return RegulationResult(
            original_text=text,
            regulated_text=regulated_text,
            applied_rules=applied_rules,
            humanlikeness_score=humanlikeness_score,
            should_send=should_send,
            rejection_reason=rejection_reason
        )
    
    def _has_ai_death_pattern(self, text: str) -> bool:
        """检测 AI 死亡模式"""
        for pattern in self.AI_DEATH_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False
    
    def _remove_ai_patterns(self, text: str) -> str:
        """移除 AI 模式"""
        for pattern in self.AI_DEATH_PATTERNS:
            text = re.sub(pattern, "", text, flags=re.IGNORECASE)
        
        # 清理
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def _is_too_perfect(self, text: str) -> bool:
        """判断是否过于完美"""
        perfect_count = 0
        
        for indicator in self.PERFECTION_INDICATORS:
            if re.search(indicator, text):
                perfect_count += 1
        
        # 检测列表结构
        if re.search(r'\d\.\s', text):  # "1. xxx 2. xxx"
            perfect_count += 1
        
        return perfect_count >= 2
    
    def _reduce_perfection(self, text: str) -> str:
        """降低完美度"""
        # 移除列表编号
        text = re.sub(r'\d+\.\s', '', text)
        
        # 移除过渡词
        transitions = ["However,", "Moreover,", "Furthermore,", "Additionally,"]
        for trans in transitions:
            text = text.replace(trans, "")
        
        # 随机删除一些连接词
        if random.random() < 0.5:
            text = text.replace(" and ", " ")
        
        # 清理
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def _has_excessive_explanation(self, text: str) -> bool:
        """检测过度解释"""
        explanation_markers = [
            "let me explain",
            "what i mean",
            "to clarify",
            "in other words"
        ]
        
        for marker in explanation_markers:
            if marker in text.lower():
                return True
        
        # 检测长度
        if len(text.split()) > 60:  # 超过60词
            return True
        
        return False
    
    def _remove_explanations(self, text: str) -> str:
        """移除多余解释"""
        sentences = text.split('.')
        
        # 只保留前2句
        if len(sentences) > 2:
            text = '. '.join(sentences[:2]).strip()
            if not text.endswith('.'):
                text += '.'
        
        return text
    
    def _check_emotional_jump(self, user_id: str, text: str) -> float:
        """检查情绪跃迁"""
        # 获取历史情绪强度
        if user_id not in self.rhythm_controller.user_rhythms:
            return 0.0
        
        rhythm = self.rhythm_controller.user_rhythms[user_id]
        
        # 计算当前情绪强度
        current_emotion = self.rhythm_controller._calculate_emotional_intensity(text)
        
        # 比较
        if rhythm.emotional_speed > 0:
            jump = abs(current_emotion - rhythm.emotional_speed)
            return jump
        
        return 0.0
    
    def _smooth_emotion(self, text: str, jump_size: float) -> str:
        """平滑情绪"""
        # 移除高强度情绪词
        high_emotion_words = [
            "love", "amazing", "wonderful", "fantastic", 
            "incredible", "awesome", "brilliant"
        ]
        
        for word in high_emotion_words:
            text = re.sub(r'\b' + word + r'\b', 'nice', text, flags=re.IGNORECASE)
        
        return text
    
    def _add_hesitation(self, text: str) -> str:
        """添加人类犹豫"""
        hesitation = random.choice(self.HUMAN_HESITATIONS)
        
        # 插入位置
        if random.random() < 0.5:
            # 句首
            text = f"{hesitation.capitalize()}, {text.lower()}"
        else:
            # 句中
            if ',' in text:
                parts = text.split(',', 1)
                text = f"{parts[0]}, {hesitation} {parts[1]}"
        
        return text
    
    def _apply_cooling(self, text: str) -> str:
        """应用冷却（缩短+降低主动性）"""
        sentences = text.split('.')
        
        # 只保留第一句
        if sentences:
            text = sentences[0].strip()
            if not text.endswith('.'):
                text += '.'
        
        # 移除问号（降低主动性）
        text = text.replace('?', '.')
        
        return text
    
    def _sounds_too_smart(self, text: str) -> bool:
        """判断是否听起来太聪明"""
        # 检测复杂词汇
        complex_words = [
            "facilitate", "utilize", "implement", "demonstrate",
            "subsequently", "consequently", "fundamental"
        ]
        
        for word in complex_words:
            if word in text.lower():
                return True
        
        # 检测长句
        avg_sentence_length = len(text.split()) / max(1, text.count('.'))
        if avg_sentence_length > 20:
            return True
        
        return False
    
    def _dumb_down(self, text: str) -> str:
        """降智处理（让回复更平易近人）"""
        # 替换复杂词
        replacements = {
            "facilitate": "help",
            "utilize": "use",
            "implement": "do",
            "demonstrate": "show",
            "subsequently": "then",
            "consequently": "so",
        }
        
        for complex_word, simple in replacements.items():
            text = re.sub(r'\b' + complex_word + r'\b', simple, text, flags=re.IGNORECASE)
        
        # 简化句子
        sentences = text.split('.')
        if len(sentences) > 2:
            text = sentences[0].strip() + '.'
        
        return text
    
    def _calculate_humanlikeness(self, text: str) -> float:
        """
        计算拟人度
        
        Returns:
            0-1 分数
        """
        score = 0.5  # 基准分
        
        # 加分项
        # 有缩写
        if re.search(r"n't|'m|'re|'ve|'ll|'d", text):
            score += 0.1
        
        # 有口语词
        casual_words = ["yeah", "kinda", "sorta", "hmm", "haha"]
        if any(word in text.lower() for word in casual_words):
            score += 0.15
        
        # 句子简短
        avg_length = len(text.split()) / max(1, text.count('.'))
        if avg_length < 15:
            score += 0.1
        
        # 减分项
        # 过于正式
        if self.register_controller.is_too_formal(text):
            score -= 0.2
        
        # 有 AI 死亡模式
        if self._has_ai_death_pattern(text):
            score -= 0.3
        
        # 过于完美
        if self._is_too_perfect(text):
            score -= 0.15
        
        return max(0.0, min(1.0, score))
    
    def _should_send(self, text: str, humanlikeness: float) -> bool:
        """判断是否应该发送"""
        # 拟人度过低，不发送
        if humanlikeness < 0.3:
            return False
        
        # 有严重 AI 模式，不发送
        if self._has_ai_death_pattern(text):
            return False
        
        return True
    
    def get_regulation_report(self, result: RegulationResult) -> str:
        """生成调节报告"""
        return f"""
=== Human-Likeness Regulation Report ===
Original: {result.original_text[:50]}...
Regulated: {result.regulated_text[:50]}...
Applied Rules: {', '.join(result.applied_rules)}
Humanlikeness Score: {result.humanlikeness_score:.2f}
Should Send: {result.should_send}
Rejection Reason: {result.rejection_reason or 'None'}
========================================
        """


# 全局单例
_regulator_agent = None

def get_regulator_agent() -> HumanLikenessRegulatorAgent:
    """获取全局拟人调节器"""
    global _regulator_agent
    if _regulator_agent is None:
        _regulator_agent = HumanLikenessRegulatorAgent()
    return _regulator_agent


# 便捷函数
def regulate_response(text: str, user_id: str, trust_level: TrustLevel,
                     stage: str, quality_score: float = 0.0) -> str:
    """调节回复（便捷函数）"""
    agent = get_regulator_agent()
    result = agent.regulate(text, user_id, trust_level, stage, quality_score)
    return result.regulated_text if result.should_send else ""
