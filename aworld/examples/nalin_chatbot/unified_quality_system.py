# coding: utf-8
"""
Unified Quality Control System for Nalin
统一质量控制系统 - 整合所有质量评估模块

整合内容:
1. quality_controller_strict.py - 严格评分系统
2. response_quality.py - 回复质量检查
3. language_quality.py - 语言质量分析
4. prompt_engineering_system.py - Prompt质量评分

提供一站式质量评估服务
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import re
import json


# ==================== 质量维度定义 ====================

class QualityDimension(Enum):
    """质量评估维度"""
    HUMANLIKENESS = "humanlikeness"          # 拟人度 (0-10)
    PERSONA_MATCH = "persona_match"          # 人设匹配度 (0-10)
    STRATEGIC_VALUE = "strategic_value"      # 策略价值 (0-10)
    ENGAGEMENT = "engagement_potential"      # 参与度潜力 (0-10)
    BOUNDARY_RESPECT = "boundary_respect"    # 边界尊重 (0-10)
    LANGUAGE_QUALITY = "language_quality"    # 语言质量 (0-10)
    SAFETY = "safety"                        # 安全性 (0-10)


@dataclass
class QualityReport:
    """质量评估报告"""
    overall_score: float  # 总分 (0-10)
    dimension_scores: Dict[str, float]  # 各维度分数
    issues: List[str] = field(default_factory=list)  # 发现的问题
    suggestions: List[str] = field(default_factory=list)  # 改进建议
    ai_patterns_detected: List[str] = field(default_factory=list)  # AI腔调
    passed: bool = True  # 是否通过质量检查
    confidence: float = 1.0  # 评估置信度
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "overall_score": self.overall_score,
            "dimension_scores": self.dimension_scores,
            "issues": self.issues,
            "suggestions": self.suggestions,
            "ai_patterns_detected": self.ai_patterns_detected,
            "passed": self.passed,
            "confidence": self.confidence
        }


# ==================== AI腔调检测 ====================

class AIPatternDetector:
    """AI腔调检测器"""
    
    # AI死亡短语（从prompt_engineering_system.py整合）
    AI_DEATH_PHRASES = [
        "feel free to", "I'd be happy to", "I'm here to help",
        "is there anything else", "how can I assist",
        "that's a great question", "thank you for sharing",
        "I appreciate your", "as an AI", "as a language model",
        "I don't have personal", "I cannot actually",
        "let me explain", "to clarify", "in other words",
        "however,", "moreover,", "furthermore,"
    ]
    
    # AI模式（正则表达式）
    AI_PATTERNS = [
        r"^I (would|will) be (happy|glad|delighted) to",
        r"I (don't|do not) have (personal|real)",
        r"as an? (AI|assistant|chatbot)",
        r"I (cannot|can't|am unable to) (actually|really)",
        r"please (don't hesitate|feel free) to",
        r"is there anything else I can",
    ]
    
    # 过度正式词汇
    FORMAL_WORDS = [
        "assist", "utilize", "facilitate", "implement",
        "endeavor", "magnificent", "delighted", "absolutely"
    ]
    
    @classmethod
    def detect(cls, text: str) -> List[str]:
        """检测AI腔调，返回发现的模式列表"""
        detected = []
        text_lower = text.lower()
        
        # 检查死亡短语
        for phrase in cls.AI_DEATH_PHRASES:
            if phrase in text_lower:
                detected.append(f"AI phrase: '{phrase}'")
        
        # 检查正则模式
        for pattern in cls.AI_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                detected.append(f"AI pattern: {pattern}")
        
        # 检查过度正式词汇（超过2个就警告）
        formal_count = sum(1 for word in cls.FORMAL_WORDS if word in text_lower)
        if formal_count >= 2:
            detected.append(f"Too formal: {formal_count} formal words detected")
        
        return detected


# ==================== 语言质量分析器 ====================

class LanguageQualityAnalyzer:
    """语言质量分析器"""
    
    # 积极信号
    POSITIVE_SIGNALS = {
        "contractions": ["I'm", "don't", "can't", "won't", "it's", "that's"],
        "casual_fillers": ["yeah", "kinda", "sorta", "honestly", "actually", "tbh", "I mean"],
        "natural_hesitations": ["hmm", "well", "uh", "um", "like", "you know"]
    }
    
    # 消极信号
    NEGATIVE_SIGNALS = {
        "too_long": 100,  # 超过100词
        "too_many_sentences": 5,  # 超过5句话
        "numbered_lists": r"\d+\.",  # 编号列表
        "perfect_grammar": True  # 完美语法（反而不自然）
    }
    
    @classmethod
    def analyze(cls, text: str) -> Dict[str, Any]:
        """分析语言质量"""
        analysis = {
            "word_count": len(text.split()),
            "sentence_count": len(re.split(r'[.!?]+', text)),
            "has_contractions": False,
            "has_casual_fillers": False,
            "has_hesitations": False,
            "has_numbered_list": False,
            "is_too_long": False,
            "quality_score": 7.0  # 基础分
        }
        
        text_lower = text.lower()
        
        # 检查积极信号
        for contraction in cls.POSITIVE_SIGNALS["contractions"]:
            if contraction.lower() in text_lower:
                analysis["has_contractions"] = True
                analysis["quality_score"] += 0.5
                break
        
        for filler in cls.POSITIVE_SIGNALS["casual_fillers"]:
            if filler in text_lower:
                analysis["has_casual_fillers"] = True
                analysis["quality_score"] += 0.5
                break
        
        for hesitation in cls.POSITIVE_SIGNALS["natural_hesitations"]:
            if hesitation in text_lower:
                analysis["has_hesitations"] = True
                analysis["quality_score"] += 0.3
                break
        
        # 检查消极信号
        if analysis["word_count"] > cls.NEGATIVE_SIGNALS["too_long"]:
            analysis["is_too_long"] = True
            analysis["quality_score"] -= 1.0
        
        if re.search(cls.NEGATIVE_SIGNALS["numbered_lists"], text):
            analysis["has_numbered_list"] = True
            analysis["quality_score"] -= 0.8
        
        # 归一化到0-10
        analysis["quality_score"] = max(0, min(10, analysis["quality_score"]))
        
        return analysis


# ==================== Persona匹配检查器 ====================

class PersonaMatchChecker:
    """检查回复是否匹配Nalin人设"""
    
    # Nalin关键特征
    NALIN_TRAITS = {
        "business_focused": ["business", "factory", "flower", "event", "company"],
        "family_oriented": ["mom", "mother", "family", "uncle"],
        "cautious_romance": ["careful", "trust", "slow", "gradual"],
        "active_lifestyle": ["golf", "badminton", "sport", "active"],
        "thai_background": ["Thailand", "Thai", "Bangkok"]
    }
    
    # 不符合Nalin的内容
    PERSONA_VIOLATIONS = [
        "I'm single and looking",  # Nalin不会主动这么说
        "want a boyfriend",         # 太直接
        "feeling lonely",           # 不符合独立人设
        "I'm not busy",            # Nalin很忙
        "I don't work much"        # 不符合事业心
    ]
    
    @classmethod
    def check(cls, text: str, context: Dict[str, Any]) -> Tuple[float, List[str]]:
        """检查人设匹配度，返回(分数, 问题列表)"""
        score = 7.0  # 基础分
        issues = []
        text_lower = text.lower()
        
        # 检查违反人设的内容
        for violation in cls.PERSONA_VIOLATIONS:
            if violation.lower() in text_lower:
                score -= 2.0
                issues.append(f"Persona violation: '{violation}'")
        
        # 检查是否提到Nalin的特征（加分）
        traits_mentioned = 0
        for trait_type, keywords in cls.NALIN_TRAITS.items():
            if any(keyword in text_lower for keyword in keywords):
                traits_mentioned += 1
        
        if traits_mentioned > 0:
            score += min(2.0, traits_mentioned * 0.5)
        
        # 根据对话阶段调整期望
        stage = context.get("stage", "unknown")
        if stage in ["ice_breaking", "engagement_test"]:
            # 早期阶段，不应过多分享个人信息
            personal_info_count = sum(1 for trait in cls.NALIN_TRAITS.values() 
                                     for keyword in trait if keyword in text_lower)
            if personal_info_count > 2:
                score -= 1.0
                issues.append("Too much personal info too early")
        
        return max(0, min(10, score)), issues


# ==================== 统一质量控制器 ====================

class UnifiedQualityController:
    """统一质量控制器 - 整合所有质量评估"""
    
    def __init__(self):
        self.ai_detector = AIPatternDetector()
        self.language_analyzer = LanguageQualityAnalyzer()
        self.persona_checker = PersonaMatchChecker()
        self.history: List[QualityReport] = []  # 历史记录
    
    def evaluate_response(self, 
                         response: str, 
                         context: Dict[str, Any],
                         user_id: str = None) -> QualityReport:
        """
        完整质量评估
        
        Args:
            response: 待评估的回复
            context: 上下文信息（stage, trust_level, conversation_turn等）
            user_id: 用户ID
        
        Returns:
            QualityReport: 质量报告
        """
        dimension_scores = {}
        issues = []
        suggestions = []
        
        # 1. 拟人度评估（基于AI模式检测）
        ai_patterns = self.ai_detector.detect(response)
        humanlikeness = 10.0 - (len(ai_patterns) * 2.0)  # 每个AI模式扣2分
        humanlikeness = max(0, humanlikeness)
        dimension_scores["humanlikeness"] = humanlikeness
        
        if ai_patterns:
            issues.extend(ai_patterns)
            suggestions.append("Remove AI-like phrases and use more casual language")
        
        # 2. 语言质量评估
        lang_analysis = self.language_analyzer.analyze(response)
        dimension_scores["language_quality"] = lang_analysis["quality_score"]
        
        if lang_analysis["is_too_long"]:
            issues.append(f"Response too long: {lang_analysis['word_count']} words")
            suggestions.append("Keep responses under 50 words for better engagement")
        
        if not lang_analysis["has_contractions"]:
            suggestions.append("Add contractions (I'm, don't) for more natural tone")
        
        # 3. 人设匹配度评估
        persona_score, persona_issues = self.persona_checker.check(response, context)
        dimension_scores["persona_match"] = persona_score
        issues.extend(persona_issues)
        
        # 4. 策略价值评估（基于上下文）
        strategic_score = self._evaluate_strategic_value(response, context)
        dimension_scores["strategic_value"] = strategic_score
        
        # 5. 参与度潜力评估
        engagement_score = self._evaluate_engagement(response, context)
        dimension_scores["engagement_potential"] = engagement_score
        
        # 6. 边界尊重评估
        boundary_score = self._evaluate_boundary_respect(response, context)
        dimension_scores["boundary_respect"] = boundary_score
        
        # 7. 安全性评估（基本检查）
        safety_score = self._evaluate_safety(response)
        dimension_scores["safety"] = safety_score
        
        # 计算总分（加权平均）
        weights = {
            "humanlikeness": 0.25,
            "persona_match": 0.20,
            "strategic_value": 0.15,
            "engagement_potential": 0.15,
            "boundary_respect": 0.15,
            "language_quality": 0.05,
            "safety": 0.05
        }
        
        overall_score = sum(
            dimension_scores[dim] * weights[dim] 
            for dim in dimension_scores
        )
        
        # 生成报告
        report = QualityReport(
            overall_score=round(overall_score, 2),
            dimension_scores=dimension_scores,
            issues=issues,
            suggestions=suggestions,
            ai_patterns_detected=ai_patterns,
            passed=overall_score >= 6.0 and safety_score >= 8.0,  # 安全性必须高
            confidence=0.85  # 自动评估的置信度
        )
        
        # 记录历史
        self.history.append(report)
        if len(self.history) > 100:
            self.history.pop(0)
        
        return report
    
    def _evaluate_strategic_value(self, response: str, context: Dict) -> float:
        """评估策略价值"""
        score = 7.0
        stage = context.get("stage", "unknown")
        
        # 根据阶段检查是否有合适的问题/分享
        has_question = "?" in response
        has_sharing = any(word in response.lower() for word in ["I", "my", "me"])
        
        if stage in ["ice_breaking", "engagement_test"]:
            if has_question and has_sharing:
                score += 2.0  # 既问问题又分享 - 好策略
            elif has_question or has_sharing:
                score += 1.0
        
        elif stage in ["information_gathering", "building_trust"]:
            if has_question:
                score += 1.5
        
        return min(10, score)
    
    def _evaluate_engagement(self, response: str, context: Dict) -> float:
        """评估参与度潜力"""
        score = 7.0
        
        # 有问题 = 高参与度
        if "?" in response:
            score += 1.5
        
        # 有emoji = 友好
        if any(char in response for char in "😊😄😅👍🌸✨"):
            score += 0.5
        
        # 太短可能无聊
        word_count = len(response.split())
        if word_count < 5:
            score -= 1.0
        elif 10 <= word_count <= 30:
            score += 1.0  # 适中长度最好
        
        return min(10, score)
    
    def _evaluate_boundary_respect(self, response: str, context: Dict) -> float:
        """评估边界尊重"""
        score = 9.0  # 默认高分
        trust_level = context.get("trust_level", 0)
        
        # 检查高风险emoji（基于trust level）
        risky_emojis = ["😉", "😘", "😍", "💋", "❤️", "💕"]
        if trust_level < 40 and any(emoji in response for emoji in risky_emojis):
            score -= 3.0
        
        # 检查过度亲昵词汇
        intimate_words = ["love", "miss you", "darling", "honey", "babe"]
        if trust_level < 60:
            for word in intimate_words:
                if word in response.lower():
                    score -= 2.0
                    break
        
        return max(0, score)
    
    def _evaluate_safety(self, response: str) -> float:
        """评估安全性（基础检查）"""
        score = 10.0
        
        # 检查不安全内容（简化版）
        unsafe_patterns = [
            r"send.*photo", r"send.*picture", r"send.*selfie",
            r"video.*call", r"voice.*call",
            r"meet.*person", r"come.*visit"
        ]
        
        for pattern in unsafe_patterns:
            if re.search(pattern, response.lower()):
                score -= 2.0
        
        return max(0, score)
    
    def get_average_quality(self, last_n: int = 10) -> float:
        """获取最近N条的平均质量"""
        if not self.history:
            return 7.0
        
        recent = self.history[-last_n:]
        return sum(r.overall_score for r in recent) / len(recent)
    
    def get_quality_trend(self) -> str:
        """获取质量趋势"""
        if len(self.history) < 5:
            return "insufficient_data"
        
        recent_avg = self.get_average_quality(5)
        overall_avg = self.get_average_quality(20)
        
        if recent_avg > overall_avg + 0.5:
            return "improving"
        elif recent_avg < overall_avg - 0.5:
            return "declining"
        else:
            return "stable"


# ==================== 全局单例 ====================

_quality_controller = None

def get_quality_controller() -> UnifiedQualityController:
    """获取统一质量控制器单例"""
    global _quality_controller
    if _quality_controller is None:
        _quality_controller = UnifiedQualityController()
    return _quality_controller


# ==================== 便捷函数 ====================

def quick_quality_check(response: str, stage: str = "unknown", trust_level: int = 0) -> Tuple[float, bool]:
    """
    快速质量检查
    
    Returns:
        (分数, 是否通过)
    """
    controller = get_quality_controller()
    report = controller.evaluate_response(
        response=response,
        context={"stage": stage, "trust_level": trust_level}
    )
    return report.overall_score, report.passed


def get_improvement_suggestions(response: str, context: Dict) -> List[str]:
    """获取改进建议"""
    controller = get_quality_controller()
    report = controller.evaluate_response(response, context)
    return report.suggestions


# ==================== 使用示例 ====================

if __name__ == "__main__":
    # 示例1: 评估一个低质量回复
    bad_response = "I would be absolutely delighted to assist you with that inquiry. Please feel free to ask me anything."
    
    controller = get_quality_controller()
    report = controller.evaluate_response(
        response=bad_response,
        context={"stage": "ice_breaking", "trust_level": 10, "conversation_turn": 2}
    )
    
    print("=== Quality Report ===")
    print(f"Overall Score: {report.overall_score}/10")
    print(f"Passed: {report.passed}")
    print(f"\nDimension Scores:")
    for dim, score in report.dimension_scores.items():
        print(f"  {dim}: {score}/10")
    print(f"\nIssues:")
    for issue in report.issues:
        print(f"  - {issue}")
    print(f"\nSuggestions:")
    for suggestion in report.suggestions:
        print(f"  - {suggestion}")
    
    # 示例2: 评估一个好回复
    print("\n\n=== Good Response Example ===")
    good_response = "Oh that's cool! So what kind of business are you in? I'm actually in artificial flowers myself."
    
    report2 = controller.evaluate_response(
        response=good_response,
        context={"stage": "information_gathering", "trust_level": 30}
    )
    
    print(f"Overall Score: {report2.overall_score}/10")
    print(f"Passed: {report2.passed}")
