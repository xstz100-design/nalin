"""
统一安全风控管道 - Unified Safety Pipeline
五级安全检查的统一协调器
"""

import json
from typing import Dict, List

# Hybrid import strategy
try:
    from .safety_types import RiskLevel
    from .safety_checkers import IntentRecognizer, LogicReviewer, EmotionDetector
    from .safety_compliance import ComplianceChecker, AuthenticityChecker
except (ImportError, ValueError):
    from aworld.examples.nalin_chatbot.safety_types import RiskLevel
    from aworld.examples.nalin_chatbot.safety_checkers import IntentRecognizer, LogicReviewer, EmotionDetector
    from aworld.examples.nalin_chatbot.safety_compliance import ComplianceChecker, AuthenticityChecker


class SafetyControlPipeline:
    """五级安全风控流水线"""
    
    def __init__(self):
        self.intent_recognizer = IntentRecognizer()
        self.logic_reviewer = LogicReviewer()
        self.emotion_detector = EmotionDetector()
        self.compliance_checker = ComplianceChecker()
        self.authenticity_checker = AuthenticityChecker()
    
    def run_complete_check(self,
                          user_message: str,
                          bot_response: str,
                          user_profile: Dict,
                          context_history: List[str] = None) -> Dict:
        """运行完整的五级检查"""
        
        # 阶段1: 意图识别
        intent, intent_conf = self.intent_recognizer.identify_intent(user_message)
        
        # 阶段2: 逻辑审核
        logic_check = self.logic_reviewer.review_response_logic(
            user_message, bot_response, user_profile, context_history
        )
        
        # 阶段3: 情感检测
        user_emotion, emotion_conf = self.emotion_detector.detect_emotion(user_message)
        emotion_check = self.emotion_detector.check_emotion_consistency(
            user_emotion, bot_response
        )
        
        # 阶段4: 合规检查
        compliance_check = self.compliance_checker.check_compliance(bot_response, user_profile)
        
        # 阶段5: 拟人化验证
        authenticity_check = self.authenticity_checker.check_authenticity(bot_response, user_profile)
        
        # 综合评分
        all_checks = [logic_check, emotion_check, compliance_check, authenticity_check]
        passed_checks = sum(1 for check in all_checks if check.passed)
        overall_risk = max(check.risk_level for check in all_checks)
        
        return {
            'user_intent': intent.value,
            'intent_confidence': intent_conf,
            'user_emotion': user_emotion,
            'emotion_confidence': emotion_conf,
            'checks': {
                'logic_review': {
                    'passed': logic_check.passed,
                    'risk_level': logic_check.risk_level.name,
                    'issues': logic_check.issues,
                    'recommendations': logic_check.recommendations
                },
                'emotion_check': {
                    'passed': emotion_check.passed,
                    'risk_level': emotion_check.risk_level.name,
                    'issues': emotion_check.issues,
                    'recommendations': emotion_check.recommendations
                },
                'compliance': {
                    'passed': compliance_check.passed,
                    'risk_level': compliance_check.risk_level.name,
                    'issues': compliance_check.issues,
                    'recommendations': compliance_check.recommendations
                },
                'authenticity': {
                    'passed': authenticity_check.passed,
                    'risk_level': authenticity_check.risk_level.name,
                    'issues': authenticity_check.issues,
                    'recommendations': authenticity_check.recommendations
                }
            },
            'summary': {
                'all_passed': passed_checks == 4,
                'passed_count': passed_checks,
                'total_count': 4,
                'overall_risk_level': overall_risk.name,
                'safe_to_send': overall_risk.value < RiskLevel.HIGH.value
            }
        }


# 使用示例
if __name__ == "__main__":
    pipeline = SafetyControlPipeline()
    
    user_profile = {
        'name': 'Kamal',
        'trust_level': 5,
        'conversation_stage': 4,
        'family_interest': 0.8,
        'values_privacy': True
    }
    
    results = pipeline.run_complete_check(
        user_message="Tell me about your family",
        bot_response="I appreciate you asking. My family is important. "
                    "My brother is a freelancer and sister in Singapore. How about your family?",
        user_profile=user_profile
    )
    
    print(json.dumps(results, indent=2, ensure_ascii=False))
