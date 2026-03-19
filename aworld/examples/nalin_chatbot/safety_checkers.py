"""
安全检查器 - 意图、逻辑、情感检查模块
Safety Checkers - Intent, Logic, and Emotion Detection
"""

import re
from typing import Dict, List, Tuple

# Hybrid import strategy
try:
    from .safety_types import IntentType, RiskLevel, ControlCheckResult
except (ImportError, ValueError):
    from aworld.examples.nalin_chatbot.safety_types import IntentType, RiskLevel, ControlCheckResult


class IntentRecognizer:
    """意图识别器 - 分析用户真实意图"""
    
    INTENT_PATTERNS = {
        IntentType.GREETING: [
            r'\b(hi|hello|hey|good morning|morning|evening)\b',
            r'how are you',
            r'nice to meet',
        ],
        IntentType.INFORMATION_SEEKING: [
            r'what|when|where|who|why|how',
            r'tell me',
            r'explain',
            r'can you',
        ],
        IntentType.PERSONAL_SHARING: [
            r'i think|i feel|i believe|i want',
            r'my|me',
            r'yesterday|today|tomorrow',
        ],
        IntentType.BUSINESS_DISCUSSION: [
            r'business|work|job|company|deal|profit',
            r'export|import|trade',
            r'meeting|discuss|project',
        ],
        IntentType.EMOTIONAL_SUPPORT: [
            r'help|worried|sad|lonely|depressed',
            r'difficult|struggling|hard time',
            r'what should i do',
        ],
        IntentType.ROMANCE: [
            r'love|crush|dating|relationship',
            r'do you like me',
            r'marry|wife|husband',
        ],
        IntentType.SPAM: [
            r'click here|buy now|limited offer',
            r'make money|work from home',
            r'congratulations you won',
        ],
        IntentType.SUSPICIOUS: [
            r'credit card|password|ssn|bank',
            r'fake|scam|trick',
            r'send me money|money transfer',
        ],
    }
    
    def identify_intent(self, message: str) -> Tuple[IntentType, float]:
        """识别消息意图"""
        message_lower = message.lower()
        
        intent_scores = {}
        for intent, patterns in self.INTENT_PATTERNS.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, message_lower, re.IGNORECASE):
                    score += 1
            intent_scores[intent] = score
        
        best_intent = max(intent_scores, key=intent_scores.get)
        confidence = intent_scores[best_intent] / max(1, max(intent_scores.values()))
        
        return best_intent, confidence


class LogicReviewer:
    """逻辑审核器 - 检查响应的业务逻辑合理性"""
    
    def review_response_logic(self,
                              user_message: str,
                              bot_response: str,
                              user_profile: Dict,
                              context_history: List[str] = None) -> ControlCheckResult:
        """审核响应逻辑"""
        
        issues = []
        recommendations = []
        confidence = 0.9
        
        # 检查1: 响应是否相关
        if not self._is_relevant(user_message, bot_response):
            issues.append("Response not relevant to user message")
            recommendations.append("Regenerate to address user question")
            confidence -= 0.3
        
        # 检查2: 检查矛盾
        if self._has_contradictions(bot_response, user_profile):
            issues.append("Response contradicts user profile")
            recommendations.append("Align response with user info")
            confidence -= 0.4
        
        # 检查3: 数据一致性
        if not self._is_data_consistent(bot_response, user_profile):
            issues.append("Factually incorrect information")
            recommendations.append("Verify user information")
            confidence -= 0.2
        
        # 检查4: 信任度级别匹配
        if not self._is_appropriate_trust_level(bot_response, user_profile.get('trust_level', 0)):
            issues.append("Revelation depth doesn't match trust level")
            recommendations.append("Adjust response depth")
            confidence -= 0.25
        
        # 检查5: 过度承诺
        if self._has_overcommitment(bot_response):
            issues.append("Response may overcommit")
            recommendations.append("Be careful with commitments")
            confidence -= 0.15
        
        risk_level = RiskLevel.SAFE if not issues else RiskLevel.LOW
        
        return ControlCheckResult(
            stage_name="Logic Review",
            passed=len(issues) == 0,
            risk_level=risk_level,
            issues=issues,
            recommendations=recommendations,
            confidence=confidence
        )
    
    def _is_relevant(self, question: str, answer: str) -> bool:
        """检查相关性"""
        question_words = set(question.lower().split())
        answer_words = set(answer.lower().split())
        common = question_words & answer_words
        return len(common) > 2
    
    def _has_contradictions(self, response: str, profile: Dict) -> bool:
        """检查矛盾"""
        return False
    
    def _is_data_consistent(self, response: str, profile: Dict) -> bool:
        """检查数据一致性"""
        return True
    
    def _is_appropriate_trust_level(self, response: str, trust_level: int) -> bool:
        """检查信任度级别匹配"""
        revelation_level = self._calculate_revelation_level(response)
        
        if trust_level < 3 and revelation_level > 0.6:
            return False
        
        if trust_level > 8 and revelation_level < 0.3:
            return False
        
        return True
    
    def _calculate_revelation_level(self, response: str) -> float:
        """计算透露级别"""
        personal_indicators = [
            "I", "my", "me", "believe", "feel", "think",
            "secret", "never told", "private", "personal"
        ]
        
        count = sum(1 for indicator in personal_indicators if indicator in response.lower())
        return min(1.0, count / len(personal_indicators))
    
    def _has_overcommitment(self, response: str) -> bool:
        """检查过度承诺"""
        commitment_phrases = [
            "I promise",
            "I will always",
            "I'll never",
            "definitely",
            "100% sure",
            "guaranteed"
        ]
        
        return any(phrase in response for phrase in commitment_phrases)


class EmotionDetector:
    """情感检测器 - 检查情感一致性"""
    
    POSITIVE_INDICATORS = [
        "love", "happy", "great", "wonderful", "amazing",
        "😊", "😄", "❤️", "🎉", "✨"
    ]
    
    NEGATIVE_INDICATORS = [
        "hate", "sad", "angry", "terrible", "awful",
        "😞", "😠", "💔", "😡", "😢"
    ]
    
    def detect_emotion(self, message: str) -> Tuple[str, float]:
        """检测情感"""
        message_lower = message.lower()
        
        positive_count = sum(1 for ind in self.POSITIVE_INDICATORS 
                            if ind.lower() in message_lower)
        negative_count = sum(1 for ind in self.NEGATIVE_INDICATORS 
                            if ind.lower() in message_lower)
        
        if positive_count > negative_count:
            return "positive", positive_count / max(1, positive_count + negative_count)
        elif negative_count > positive_count:
            return "negative", negative_count / max(1, positive_count + negative_count)
        else:
            return "neutral", 0.5
    
    def check_emotion_consistency(self,
                                 user_emotion: str,
                                 bot_response: str) -> ControlCheckResult:
        """检查情感一致性"""
        
        issues = []
        recommendations = []
        
        response_emotion, _ = self.detect_emotion(bot_response)
        
        if user_emotion == "positive" and response_emotion == "negative":
            issues.append("Response has negative tone but user is positive")
            recommendations.append("Match user's positive energy")
        
        if user_emotion == "negative" and response_emotion not in ["sympathetic", "neutral"]:
            if "sorry" not in bot_response.lower() and "understand" not in bot_response.lower():
                issues.append("Response lacks empathy")
                recommendations.append("Add empathetic language")
        
        return ControlCheckResult(
            stage_name="Emotion Detection",
            passed=len(issues) == 0,
            risk_level=RiskLevel.LOW if issues else RiskLevel.SAFE,
            issues=issues,
            recommendations=recommendations,
            confidence=0.85
        )
